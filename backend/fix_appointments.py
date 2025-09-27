#!/usr/bin/env python3
"""
Script to fix appointment database schema and test the appointment booking system
"""

import sqlite3
import sys
import os
from datetime import datetime

def fix_appointments_table():
    """Add missing appointment_type column to appointments table"""
    try:
        # Connect to database
        conn = sqlite3.connect('calmcloud.db')
        cursor = conn.cursor()
        
        print("🔧 Fixing appointments table schema...")
        
        # Check if appointment_type column exists
        cursor.execute("PRAGMA table_info(appointments)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'appointment_type' not in columns:
            print("➕ Adding appointment_type column...")
            cursor.execute("""
                ALTER TABLE appointments 
                ADD COLUMN appointment_type TEXT DEFAULT 'individual'
            """)
            print("✅ appointment_type column added successfully")
        else:
            print("✅ appointment_type column already exists")
        
        # Update existing appointments to have default appointment_type
        cursor.execute("""
            UPDATE appointments 
            SET appointment_type = 'individual' 
            WHERE appointment_type IS NULL
        """)
        
        conn.commit()
        
        # Verify the table structure
        print("\n📋 Current appointments table structure:")
        cursor.execute("PRAGMA table_info(appointments)")
        columns = cursor.fetchall()
        
        for column in columns:
            print(f"   {column[1]} ({column[2]}) - {'NOT NULL' if column[3] else 'NULL'}")
        
        # Show sample data
        cursor.execute("SELECT COUNT(*) FROM appointments")
        count = cursor.fetchone()[0]
        print(f"\n📊 Total appointments in database: {count}")
        
        if count > 0:
            print("\n📝 Sample appointments:")
            cursor.execute("""
                SELECT 
                    a.id,
                    a.appointment_date,
                    a.appointment_type,
                    a.status,
                    u1.full_name as student_name,
                    u2.full_name as counselor_name
                FROM appointments a
                LEFT JOIN users u1 ON a.student_id = u1.id
                LEFT JOIN users u2 ON a.counselor_id = u2.id
                ORDER BY a.created_at DESC
                LIMIT 5
            """)
            
            appointments = cursor.fetchall()
            for apt in appointments:
                print(f"   ID: {apt[0]} | {apt[1]} | {apt[2]} | {apt[3]} | {apt[4]} → {apt[5]}")
        
        conn.close()
        print("\n✅ Database schema fixed successfully!")
        return True
        
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_appointment_api():
    """Test the appointment booking API"""
    print("\n🧪 Testing appointment booking API...")
    
    try:
        import requests
        import json
        
        # Test endpoint
        url = "http://localhost:8000/api/appointments/book-simple"
        
        # Test data
        test_data = {
            "counselor_name": "Dr. Sarah Smith",
            "appointment_date": "2024-01-20T14:00:00",
            "appointment_type": "individual",
            "duration": 60,
            "notes": "Test appointment booking",
            "is_emergency": False,
            "contact_preference": "email"
        }
        
        # Test without authentication (should fail)
        print("🔒 Testing without authentication...")
        response = requests.post(url, json=test_data)
        print(f"   Status: {response.status_code} (Expected: 401)")
        
        if response.status_code == 401:
            print("✅ Authentication check working correctly")
        else:
            print("⚠️  Authentication might not be working properly")
        
        print("\n💡 To test with authentication:")
        print("   1. Start the backend server: python main.py")
        print("   2. Login through the frontend to get auth token")
        print("   3. Use the token to test appointment booking")
        
    except ImportError:
        print("⚠️  requests library not installed. Skipping API test.")
        print("   Install with: pip install requests")
    except requests.exceptions.ConnectionError:
        print("⚠️  Backend server not running. Start with: python main.py")
    except Exception as e:
        print(f"❌ API test error: {e}")

def create_test_data():
    """Create test counselors and users for appointment testing"""
    try:
        conn = sqlite3.connect('calmcloud.db')
        cursor = conn.cursor()
        
        print("\n👥 Creating test data...")
        
        # Check if test counselors exist
        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'counselor'")
        counselor_count = cursor.fetchone()[0]
        
        if counselor_count == 0:
            print("➕ Creating test counselors...")
            
            # Create test counselors (password hash for 'password123')
            password_hash = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj3QJflLxQxe"
            
            counselors = [
                ("dr.smith@calmcloud.com", "dr_smith", "Dr. Sarah Smith", "Anxiety & Depression Specialist"),
                ("dr.patel@calmcloud.com", "dr_patel", "Dr. Raj Patel", "Academic Stress & Career Counseling"),
                ("dr.sharma@calmcloud.com", "dr_sharma", "Dr. Priya Sharma", "Relationship & Social Issues")
            ]
            
            for email, username, full_name, specialization in counselors:
                cursor.execute("""
                    INSERT OR IGNORE INTO users 
                    (email, username, hashed_password, full_name, role, is_active, is_verified, created_at)
                    VALUES (?, ?, ?, ?, 'counselor', 1, 1, ?)
                """, (email, username, password_hash, full_name, datetime.now()))
                
                # Get the user ID and create counselor profile
                cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
                user_id = cursor.fetchone()[0]
                
                cursor.execute("""
                    INSERT OR IGNORE INTO counselors
                    (user_id, specialization, license_number, experience_years, bio, is_available, rating)
                    VALUES (?, ?, ?, ?, ?, 1, 4.8)
                """, (user_id, specialization, f"LIC{user_id:04d}", 8, f"Expert in {specialization.lower()}", ))
            
            conn.commit()
            print("✅ Test counselors created")
        else:
            print(f"✅ Found {counselor_count} existing counselors")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Error creating test data: {e}")

def main():
    print("🏥 CalmCloud Appointment System Fix")
    print("=" * 50)
    
    # Change to backend directory
    if not os.path.exists('calmcloud.db'):
        print("❌ Database not found. Make sure you're in the backend directory.")
        print("   Run: cd backend")
        return
    
    # Fix database schema
    if not fix_appointments_table():
        print("❌ Failed to fix database schema")
        return
    
    # Create test data
    create_test_data()
    
    # Test API
    test_appointment_api()
    
    print("\n🎉 Appointment system fix completed!")
    print("\n📝 Next steps:")
    print("   1. Start backend: python main.py")
    print("   2. Open appointments.html in browser")
    print("   3. Login with test account")
    print("   4. Try booking an appointment")
    print("\n🔑 Test login credentials:")
    print("   Email: test@example.com")
    print("   Password: password123")

if __name__ == "__main__":
    main()
