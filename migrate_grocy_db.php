<?php
/**
 * PHP migration script to add parent_id to Grocy locations table
 */

$dbPath = '/config/data/grocy.db';

echo str_repeat('=', 50) . "\n";
echo "Grocy Location Hierarchy Migration\n";
echo str_repeat('=', 50) . "\n";
echo "Database: $dbPath\n\n";

if (!file_exists($dbPath)) {
    echo "✗ Database not found at $dbPath\n";
    exit(1);
}

// Create backup
$backupPath = $dbPath . '.backup.' . date('Ymd_His');
echo "Creating backup...\n";
if (copy($dbPath, $backupPath)) {
    echo "✓ Backup created: $backupPath\n";
} else {
    echo "✗ Backup failed\n";
    exit(1);
}

echo "\n";

try {
    $db = new PDO('sqlite:' . $dbPath);
    $db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
    
    // Check if parent_id exists
    $result = $db->query("PRAGMA table_info(locations)");
    $columns = [];
    foreach ($result as $row) {
        $columns[] = $row['name'];
    }
    
    if (in_array('parent_id', $columns)) {
        echo "✓ parent_id column already exists\n";
    } else {
        echo "Adding parent_id column...\n";
        $db->exec('ALTER TABLE locations ADD COLUMN parent_id INTEGER REFERENCES locations(id) ON DELETE CASCADE');
        echo "✓ parent_id column added successfully\n";
    }
    
    $db = null;
    
    echo "\n";
    echo str_repeat('=', 50) . "\n";
    echo "Migration completed successfully!\n";
    echo str_repeat('=', 50) . "\n";
    echo "\n";
    echo "You can now use hierarchical locations:\n";
    echo "  House → Freezer\n";
    echo "  House → Cupboard\n";
    echo "  Garage → Shelf 1\n";
    echo "\n";
    
    exit(0);
    
} catch (Exception $e) {
    echo "✗ Migration failed: " . $e->getMessage() . "\n";
    exit(1);
}
