"""
Python migration script to add parent_id to Grocy locations table
Can be run from any container with Python and sqlite3
"""
import sqlite3
import os
import shutil
from datetime import datetime

def migrate_grocy_database():
    """Add parent_id column to locations table"""
    
    # Database path in Grocy container
    db_path = "/config/data/grocy.db"
    
    if not os.path.exists(db_path):
        print(f"✗ Database not found at {db_path}")
        return False
    
    print("=" * 50)
    print("Grocy Location Hierarchy Migration")
    print("=" * 50)
    print(f"Database: {db_path}")
    print()
    
    # Create backup
    backup_path = f"{db_path}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    print("Creating backup...")
    try:
        shutil.copy2(db_path, backup_path)
        print(f"✓ Backup created: {backup_path}")
    except Exception as e:
        print(f"✗ Backup failed: {e}")
        return False
    
    print()
    
    # Connect and migrate
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if parent_id exists
        cursor.execute("PRAGMA table_info(locations)")
        columns = [row[1] for row in cursor.fetchall()]
        
        if 'parent_id' in columns:
            print("✓ parent_id column already exists")
        else:
            print("Adding parent_id column...")
            cursor.execute("""
                ALTER TABLE locations 
                ADD COLUMN parent_id INTEGER 
                REFERENCES locations(id) ON DELETE CASCADE
            """)
            conn.commit()
            print("✓ parent_id column added successfully")
        
        conn.close()
        
        print()
        print("=" * 50)
        print("Migration completed successfully!")
        print("=" * 50)
        print()
        print("You can now use hierarchical locations:")
        print("  House → Freezer")
        print("  House → Cupboard")
        print("  Garage → Shelf 1")
        print()
        
        return True
        
    except Exception as e:
        print(f"✗ Migration failed: {e}")
        return False

if __name__ == '__main__':
    success = migrate_grocy_database()
    exit(0 if success else 1)
