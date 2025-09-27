#!/usr/bin/env python3
"""
Database migration script to add appointment_type column
"""

import sqlite3
import os

def migrate_appointments_table():
    """Add appointment_type column to appointments table"""
    
    if not os.path.exists('calmcloud.db'):
        print("❌ Database file not found. Please run from backend directory.")
        return False
    
    try:
        conn = sqlite3.connect('calmcloud.db')
        cursor = conn.cursor()
        
        print("🔧 Migrating appointments table...")
        
        # Check current table structure
        cursor.execute("PRAGMA table_info(appointments)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'appointment_type' not in columns:
            print("➕ Adding appointment_type column...")
            cursor.execute("""
                ALTER TABLE appointments 
                ADD COLUMN appointment_type TEXT DEFAULT 'individual'
            """)
            print("✅ Column added successfully")
        else:
            print("✅ appointment_type column already exists")
        
        # Update any NULL values
        cursor.execute("""
            UPDATE appointments 
            SET appointment_type = 'individual' 
            WHERE appointment_type IS NULL OR appointment_type = ''
        """)
        
        conn.commit()
        conn.close()
        
        print("✅ Migration completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        return False

if __name__ == "__main__":
    migrate_appointments_table()
