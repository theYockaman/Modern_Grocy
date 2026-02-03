#!/bin/bash
# Migration script to add parent_id to Grocy locations table
# Run this from the Grocy container or where Grocy database is accessible

GROCY_DB_PATH="/config/data/grocy.db"

echo "========================================"
echo "Grocy Location Hierarchy Migration"
echo "========================================"
echo "Database: $GROCY_DB_PATH"
echo ""

# Backup database
echo "Creating backup..."
cp "$GROCY_DB_PATH" "${GROCY_DB_PATH}.backup.$(date +%Y%m%d_%H%M%S)"
echo "✓ Backup created"
echo ""

# Check if parent_id already exists
if sqlite3 "$GROCY_DB_PATH" "PRAGMA table_info(locations);" | grep -q "parent_id"; then
    echo "✓ parent_id column already exists"
else
    echo "Adding parent_id column..."
    sqlite3 "$GROCY_DB_PATH" << EOF
ALTER TABLE locations ADD COLUMN parent_id INTEGER REFERENCES locations(id) ON DELETE CASCADE;
EOF
    
    if [ $? -eq 0 ]; then
        echo "✓ parent_id column added successfully"
    else
        echo "✗ Failed to add parent_id column"
        exit 1
    fi
fi

echo ""
echo "========================================"
echo "Migration completed successfully!"
echo "========================================"
echo ""
echo "You can now use hierarchical locations:"
echo "  House → Freezer"
echo "  House → Cupboard"
echo "  Garage → Shelf 1"
echo ""
