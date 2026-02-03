"""
Database migration script for Modern Grocy
Adds parent_id column to locations table for hierarchical organization
"""
import sqlite3
import os
import sys

def migrate_locations_table(grocy_db_path):
    """Add parent_id column to locations table if it doesn't exist"""
    try:
        conn = sqlite3.connect(grocy_db_path)
        cursor = conn.cursor()
        
        # Check if parent_id column exists
        cursor.execute("PRAGMA table_info(locations)")
        columns = [row[1] for row in cursor.fetchall()]
        
        if 'parent_id' not in columns:
            print("Adding parent_id column to locations table...")
            cursor.execute("""
                ALTER TABLE locations 
                ADD COLUMN parent_id INTEGER 
                REFERENCES locations(id) ON DELETE CASCADE
            """)
            conn.commit()
            print("✓ Successfully added parent_id column")
        else:
            print("✓ parent_id column already exists")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ Error migrating database: {str(e)}")
        return False


def main():
    """Main migration script"""
    # Default Grocy database path (adjust if needed)
    grocy_db_path = os.getenv('GROCY_DB_PATH', '/var/www/data/grocy.db')
    
    print("=" * 50)
    print("Modern Grocy Database Migration")
    print("=" * 50)
    print(f"Database path: {grocy_db_path}")
    print()
    
    if not os.path.exists(grocy_db_path):
        print(f"✗ Database not found at {grocy_db_path}")
        print("Please set GROCY_DB_PATH environment variable")
        sys.exit(1)
    
    # Backup database
    backup_path = f"{grocy_db_path}.backup"
    print(f"Creating backup at {backup_path}...")
    
    try:
        import shutil
        shutil.copy2(grocy_db_path, backup_path)
        print("✓ Backup created successfully")
        print()
    except Exception as e:
        print(f"✗ Failed to create backup: {str(e)}")
        sys.exit(1)
    
    # Run migrations
    if migrate_locations_table(grocy_db_path):
        print()
        print("=" * 50)
        print("Migration completed successfully!")
        print("=" * 50)
    else:
        print()
        print("=" * 50)
        print("Migration failed!")
        print("=" * 50)
        sys.exit(1)


if __name__ == '__main__':
    main()
