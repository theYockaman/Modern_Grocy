"""Modern Grocy's tools for AI clients, over MCP (Model Context Protocol).

Off unless MCP_ENABLED=true. It runs as its own small server on 127.0.0.1 (MCP_PORT, 1051), so only this computer can
reach it. Every client signs in with a token made here, which acts as one Grocy user (only its hash is kept, in
var/mcp-tokens.json):

    python mcp_server.py create Winston --user alex            # reads only
    python mcp_server.py create Winston --user alex --write    # may also change stock and the shopping list
    python mcp_server.py list
    python mcp_server.py revoke <id>
    python mcp_server.py serve                                 # the server, at http://127.0.0.1:1051/mcp
    python mcp_server.py stdio                                 # for a client that starts this itself (MODERN_GROCY_MCP_TOKEN)

Like the web app, the tools reach Grocy with GROCY_URL and GROCY_API_KEY. No tool deletes a product, empties the
shopping list or looks a barcode up online.
"""
from __future__ import annotations

import logging
import os
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Annotated, Any, Optional

from pydantic import Field
from tool_kit import McpApp, TokenFile, ToolContext, ToolError, tool
from tool_kit.mcp.server.tokens import tokens_command

from app.grocy_api import GrocyAPI, GrocyAPIException

logger = logging.getLogger("modern-grocy.mcp")

HERE = Path(__file__).resolve().parent
PATH = "/mcp"
MOST = 50  # rows in one answer
ProductId = Annotated[int, Field(ge=1, description="The product's id, from find_product or find_stock")]
Amount = Annotated[float, Field(gt=0, le=10000, description="How many, in the product's stock unit")]


def enabled() -> bool:
    """Whether MCP_ENABLED is on."""
    return os.environ.get("MCP_ENABLED", "").strip().lower() in {"1", "true", "yes", "on"}


def grocy() -> GrocyAPI:
    """Grocy, as the web app reaches it."""
    return GrocyAPI(os.environ.get("GROCY_URL", "http://localhost:9283"), os.environ.get("GROCY_API_KEY", ""))


def ask(what: str, *args: Any, **kwargs: Any) -> Any:
    """Call one GrocyAPI method; a failure becomes a short tool error (never Grocy's address or key)."""
    try:
        return getattr(grocy(), what)(*args, **kwargs)
    except GrocyAPIException as exc:
        status = next((word for word in str(exc).split() if word.isdigit() and len(word) == 3), "")
        if status in {"400", "404"}:
            raise ToolError("Grocy refused this: check the product id with find_product, and that there is "
                            "enough in stock.") from exc
        raise ToolError("Grocy can't be reached right now.") from exc


def has(words: str, *texts: Any) -> bool:
    """Whether every word is somewhere in the texts."""
    text = " ".join(str(t or "") for t in texts).lower()
    return all(word in text for word in words.lower().split())


def names() -> dict[int, str]:
    """Every product's name by id."""
    return {p["id"]: p.get("name", "") for p in ask("get_products")}


@tool(read_only=True)
def find_product(
    ctx: ToolContext,
    words: Annotated[str, Field(max_length=100, description="Words in the product's name, like milk")],
) -> dict:
    """Find products Grocy knows by name, with their ids. Other tools take the id."""
    found = [{"id": p["id"], "name": p.get("name")} for p in ask("get_products") if has(words, p.get("name"))]
    return {"total": len(found), "products": found[:MOST]}


@tool(read_only=True)
def find_stock(
    ctx: ToolContext,
    words: Annotated[str, Field(max_length=100, description="Words in the product's name. Empty means "
                                                            "everything")] = "",
    expiring_within_days: Annotated[Optional[int], Field(ge=0, le=365, description="Only what expires within this "
                                                                                    "many days, or already has")] = None,
) -> dict:
    """What is in stock: how much of each product, how much is opened, and when the soonest of it expires. Soonest
    first."""
    rows = []
    for entry in ask("get_stock"):
        product = entry.get("product") or {}
        name = product.get("name") or ""
        if not has(words, name):
            continue
        rows.append({"product_id": int(entry.get("product_id") or product.get("id") or 0), "name": name,
                     "amount": float(entry.get("amount") or 0), "opened": float(entry.get("amount_opened") or 0),
                     "best_before": entry.get("best_before_date")})
    if expiring_within_days is not None:
        last = (date.today() + timedelta(days=expiring_within_days)).isoformat()
        rows = [r for r in rows if r["best_before"] and r["best_before"] <= last]
    rows.sort(key=lambda r: r["best_before"] or "9999")
    return {"today": date.today().isoformat(), "total": len(rows), "stock": rows[:MOST]}


@tool(read_only=True)
def list_shopping_list(ctx: ToolContext) -> dict:
    """What is on the shopping list, with amounts and notes."""
    known = names()
    items = [{"product_id": i.get("product_id"), "name": known.get(i.get("product_id")) or i.get("note") or "",
              "amount": float(i.get("amount") or 0), "note": i.get("note") or ""}
             for i in ask("get_shopping_list")]
    return {"total": len(items), "items": items[:MOST]}


@tool
def add_to_shopping_list(
    ctx: ToolContext, product_id: ProductId, amount: Amount = 1,
    note: Annotated[str, Field(max_length=200, description="Anything to remember, like the brand")] = "",
) -> dict:
    """Put a product on the shopping list."""
    ask("add_to_shopping_list", product_id, amount, note or None)
    return {"added": {"product_id": product_id, "amount": amount, "note": note}}


@tool
def add_stock(
    ctx: ToolContext, product_id: ProductId, amount: Amount = 1,
    best_before: Annotated[Optional[str], Field(pattern=r"^\d{4}-\d{2}-\d{2}$", description="When it expires, like "
                                                "2026-03-31. Leave out for never")] = None,
) -> dict:
    """Record that some of a product was bought or added to the house."""
    ask("add_stock", product_id=product_id, amount=amount, best_before_date=best_before)
    return {"added": {"product_id": product_id, "amount": amount, "best_before": best_before}}


@tool
def use_stock(
    ctx: ToolContext, product_id: ProductId, amount: Amount = 1,
    spoiled: Annotated[bool, Field(description="True when it went off and was thrown away")] = False,
) -> dict:
    """Record that some of a product was used up (or thrown away because it spoiled)."""
    ask("consume_stock", product_id=product_id, amount=amount, spoiled=spoiled)
    return {"used": {"product_id": product_id, "amount": amount, "spoiled": spoiled}}


@tool
def mark_opened(ctx: ToolContext, product_id: ProductId, amount: Amount = 1) -> dict:
    """Record that some of a product was opened, which often shortens how long it keeps."""
    ask("open_product", product_id=product_id, amount=amount)
    return {"opened": {"product_id": product_id, "amount": amount}}


TOOLS = [find_product, find_stock, list_shopping_list, add_to_shopping_list, add_stock, use_stock, mark_opened]


def grocy_user(user_id: str) -> Optional[dict]:
    """The Grocy user with this id, while they still exist; None when Grocy says no or can't be reached."""
    try:
        return next((u for u in grocy().get_users() if str(u.get("id")) == user_id), None)
    except GrocyAPIException:
        return None


def token_file() -> TokenFile:
    """The clients' tokens (hashes only). A token stops working when its Grocy user is removed."""
    return TokenFile(Path(os.environ.get("MCP_TOKENS_FILE") or HERE / "var" / "mcp-tokens.json"), grocy_user)


def log_call(record: Any) -> None:
    """Log which tool was called, for which user, and how it went; never its arguments or result."""
    logger.info("mcp.call tool=%s user=%s outcome=%s ms=%d", record.tool, record.user_id, record.outcome,
                round(record.duration_ms))


def make_mcp() -> McpApp:
    """The MCP server over TOOLS."""
    origins = [o.strip() for o in os.environ.get("MCP_ALLOWED_ORIGINS", "").split(",") if o.strip()]
    return McpApp("modern-grocy", TOOLS, authenticate=token_file().authenticate, enabled=enabled(),
                  allowed_origins=origins, path=PATH, on_call=log_call,
                  instructions="Modern Grocy: the household's food stock and shopping list, kept in Grocy.")


def http_app(mcp: McpApp) -> Any:
    """``mcp`` as a web app of its own, with nothing else on its port."""
    from starlette.applications import Starlette
    from starlette.routing import Route

    return Starlette(routes=[Route(mcp.path, mcp, methods=["GET", "POST", "DELETE"])], lifespan=lambda _: mcp.lifespan())


def main(argv: list[str]) -> int:
    """The command line: see the top of this file."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    if argv == ["stdio"]:
        make_mcp().serve_stdio(os.environ.get("MODERN_GROCY_MCP_TOKEN"))
        return 0
    if argv == ["serve"]:
        if not enabled():
            print("MCP is off: set MCP_ENABLED=true (in .env) to switch it on.")
            return 1
        import uvicorn

        uvicorn.run(http_app(make_mcp()), host=os.environ.get("MCP_HOST", "127.0.0.1"),
                    port=int(os.environ.get("MCP_PORT", "1051")), log_level="warning", access_log=False)
        return 0

    def user_id(name: str) -> Optional[int]:
        """The id of the Grocy user with this username."""
        users = grocy().get_users()
        found = next((u for u in users if str(u.get("username", "")).lower() == name.lower()), None)
        return found["id"] if found else None

    try:
        return tokens_command(token_file(), argv, prog="mcp_server.py", user_id=user_id)
    except GrocyAPIException:
        print("Grocy can't be reached, so the user can't be checked: check GROCY_URL and GROCY_API_KEY.")
        return 1


if __name__ == "__main__":
    from dotenv import load_dotenv

    load_dotenv(HERE / ".env")
    sys.exit(main(sys.argv[1:]))
