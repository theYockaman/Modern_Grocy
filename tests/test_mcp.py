"""The MCP tools (mcp_server.py), through a real server and a real MCP client, against a made-up Grocy."""
import asyncio
import threading
import time
from datetime import date, timedelta

import pytest

pytest.importorskip("tool_kit", reason="the MCP tools need: pip install -r requirements-mcp.txt")

import httpx  # noqa: E402
import uvicorn  # noqa: E402
from tool_kit import connect  # noqa: E402
from tool_kit.mcp.client.import_tools import import_tools  # noqa: E402
from tool_kit.registry.execution import ToolExecutor  # noqa: E402
from tool_kit.testing.mcp_check import check_server  # noqa: E402

import mcp_server  # noqa: E402
from app.grocy_api import GrocyAPI, GrocyAPIException  # noqa: E402

SOON = (date.today() + timedelta(days=2)).isoformat()


class FakeGrocy:
    """Grocy's API, as far as the tools use it, in memory."""

    def __init__(self):
        self.users = [{"id": 1, "username": "alex"}, {"id": 2, "username": "sam"}]
        self.products = [{"id": 1, "name": "Whole milk"}, {"id": 2, "name": "Rice"}]
        self.stock = {1: {"amount": 2, "amount_opened": 1, "best_before_date": SOON}, 2: {"amount": 1, "amount_opened": 0,
                                                                                          "best_before_date": "2999-12-31"}}
        self.shopping = []
        self.calls = []

    def request(self, api, method, endpoint, **kwargs):
        """Answer like Grocy; record what was sent."""
        self.calls.append((method, endpoint, kwargs.get("json"), api.api_key))
        body = kwargs.get("json") or {}
        if endpoint == "/users":
            return self.users
        if endpoint == "/objects/products":
            return self.products
        if endpoint == "/stock":
            return [{"product_id": pid, "product": next(p for p in self.products if p["id"] == pid), **s}
                    for pid, s in self.stock.items() if s["amount"] > 0]
        if endpoint == "/objects/shopping_list":
            return self.shopping
        if endpoint == "/stock/shoppinglist/add-product":
            self.shopping.append({"id": len(self.shopping) + 1, **body})
            return {}
        product_id = int(endpoint.split("/")[3]) if endpoint.startswith("/stock/products/") else 0
        if product_id not in self.stock:
            raise GrocyAPIException("API request failed: 400 Client Error: Bad Request for url: http://grocy/api")
        if endpoint.endswith("/add"):
            self.stock[product_id]["amount"] += body["amount"]
        elif endpoint.endswith("/consume"):
            if body["amount"] > self.stock[product_id]["amount"]:
                raise GrocyAPIException("API request failed: 400 Client Error: Bad Request for url: http://grocy/api")
            self.stock[product_id]["amount"] -= body["amount"]
        elif endpoint.endswith("/open"):
            self.stock[product_id]["amount_opened"] += body["amount"]
        return {}


class Server:
    """mcp_server on a free port, with alex's tokens."""

    def __init__(self, url, fake):
        self.url, self.fake = url, fake
        self.tokens = mcp_server.token_file()
        self.read, _ = self.tokens.create("reader", user_id=1)
        self.write, _ = self.tokens.create("writer", user_id=1, write=True)
        self.old, row = self.tokens.create("old", user_id=1)
        self.tokens.revoke(row.id)


@pytest.fixture
def fake(monkeypatch, tmp_path):
    """A made-up Grocy, and a token file of the test's own."""
    grocy = FakeGrocy()
    monkeypatch.setattr(GrocyAPI, "_make_request", lambda api, method, endpoint, **kw: grocy.request(api, method,
                                                                                                    endpoint, **kw))
    monkeypatch.setenv("GROCY_API_KEY", "grocy-key-not-shown")
    monkeypatch.setenv("MCP_TOKENS_FILE", str(tmp_path / "mcp-tokens.json"))
    return grocy


@pytest.fixture
def server(fake, monkeypatch, request):
    """The MCP server on a free port (on, or as ``request.param`` says)."""
    monkeypatch.setenv("MCP_ENABLED", "true" if getattr(request, "param", True) else "false")
    api = uvicorn.Server(uvicorn.Config(mcp_server.http_app(mcp_server.make_mcp()), port=0, log_level="warning"))
    thread = threading.Thread(target=api.run, daemon=True)
    thread.start()
    while not api.started:
        assert thread.is_alive(), "the MCP server did not start"
        time.sleep(0.05)
    yield Server(f"http://127.0.0.1:{api.servers[0].sockets[0].getsockname()[1]}/mcp", fake)
    api.should_exit = True
    thread.join(10)


def bearer(token):
    """The sign-in header."""
    return {"Authorization": f"Bearer {token}"}


def test_the_shared_rules(server):
    """Sign-in, refusals, names and approval for changes: the check every app passes."""
    checks = asyncio.run(check_server(server.url, server.read, write_token=server.write, revoked_token=server.old))
    assert [c for c in checks if not c.ok] == []


@pytest.mark.parametrize("server", [False], indirect=True)
def test_off_by_default(server):
    """Without MCP_ENABLED there is nothing at /mcp, even for a good token."""
    assert httpx.post(server.url, json={}, headers=bearer(server.write)).status_code == 404


def test_reading_stock(server):
    """Products are found by name; stock comes soonest to expire first, and can be narrowed."""
    async def check():
        async with connect(server.url, headers=bearer(server.read)) as session:
            tools = ToolExecutor(await import_tools(session, confirm="writes"))
            assert (await tools.call("find_product", {"words": "milk"})).structured_content["products"] == [
                {"id": 1, "name": "Whole milk"}]
            stock = (await tools.call("find_stock", {})).structured_content["stock"]
            assert [s["name"] for s in stock] == ["Whole milk", "Rice"] and stock[0]["opened"] == 1
            soon = (await tools.call("find_stock", {"expiring_within_days": 7})).structured_content
            assert [s["name"] for s in soon["stock"]] == ["Whole milk"]
    asyncio.run(check())


def test_changes_wait_for_approval(server):
    """Stock and the shopping list change only after the person says yes; Grocy's refusals come back plainly."""
    async def check():
        async with connect(server.url, headers=bearer(server.write)) as session:
            tools = await import_tools(session, confirm="writes")
            nobody = ToolExecutor(tools)
            assert (await nobody.call("add_to_shopping_list", {"product_id": 2, "amount": 2})).pending_approval
            assert server.fake.shopping == []
            person = ToolExecutor(tools, authorize=lambda tool, arguments, context: True)
            await person.call("add_to_shopping_list", {"product_id": 2, "amount": 2, "note": "basmati"})
            listed = (await nobody.call("list_shopping_list", {})).structured_content
            assert listed["items"] == [{"product_id": 2, "name": "Rice", "amount": 2.0, "note": "basmati"}]
            await person.call("add_stock", {"product_id": 1, "amount": 1, "best_before": SOON})
            await person.call("use_stock", {"product_id": 1, "amount": 2})
            await person.call("mark_opened", {"product_id": 2})
            assert server.fake.stock[1]["amount"] == 1 and server.fake.stock[2]["amount_opened"] == 1
            refused = await person.call("use_stock", {"product_id": 1, "amount": 50})
            assert "Grocy refused this" in refused.text and "grocy" not in refused.text.split("Grocy")[1]
            names = {t.name for t in (await session.list_tools()).tools}
            assert not any(w in n for n in names for w in ("delete", "remove", "clear"))
    asyncio.run(check())
    assert all(key == "grocy-key-not-shown" for *_, key in server.fake.calls)


def test_grocy_down(server, monkeypatch):
    """When Grocy can't be reached, a tool says so without its address; with no way to check the user, sign-in fails."""
    working = GrocyAPI._make_request

    def stock_down(api, method, endpoint, **kw):
        if endpoint == "/users":
            return working(api, method, endpoint, **kw)
        raise GrocyAPIException("API request failed: HTTPConnectionPool(host='grocy.internal', port=80)")

    async def check():
        async with connect(server.url, headers=bearer(server.read)) as session:
            return await session.call_tool("find_stock", {})

    monkeypatch.setattr(GrocyAPI, "_make_request", stock_down)
    result = asyncio.run(check())
    assert result.isError and "can't be reached" in result.content[0].text and "internal" not in result.content[0].text

    def all_down(api, method, endpoint, **kw):
        raise GrocyAPIException("API request failed: HTTPConnectionPool(host='grocy.internal', port=80)")

    monkeypatch.setattr(GrocyAPI, "_make_request", all_down)
    assert httpx.post(server.url, json={}, headers=bearer(server.read)).status_code == 401


def test_removed_user_loses_access(server):
    """A token stops working once its Grocy user is gone."""
    server.fake.users = [{"id": 2, "username": "sam"}]
    assert httpx.post(server.url, json={}, headers=bearer(server.read)).status_code == 401


def test_token_command(fake, capsys):
    """``create --user`` prints a token once (hash stored), ``revoke`` stops it; unknown users are refused."""
    assert mcp_server.main(["create", "Winston", "--user", "alex"]) == 0
    token = next(word for word in capsys.readouterr().out.split() if word.startswith("mcp_"))
    tokens = mcp_server.token_file()
    assert tokens.authenticate(token).access == "read"
    assert mcp_server.main(["create", "x", "--user", "nobody"]) == 1
    assert mcp_server.main(["revoke", tokens.tokens()[0].id]) == 0
    assert tokens.authenticate(token) is None


def test_token_command_with_grocy_down(fake, monkeypatch, capsys):
    """Making a token while Grocy can't be reached says so plainly, and makes nothing."""
    def down(api, method, endpoint, **kw):
        raise GrocyAPIException("API request failed: HTTPConnectionPool(host='grocy.internal', port=80)")

    monkeypatch.setattr(GrocyAPI, "_make_request", down)
    assert mcp_server.main(["create", "Winston", "--user", "alex"]) == 1
    assert "can't be reached" in capsys.readouterr().out
    assert mcp_server.token_file().tokens() == []
