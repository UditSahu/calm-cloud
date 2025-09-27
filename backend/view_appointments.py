#!/usr/bin/env python3
"""
Script to view all appointment bookings in the CalmCloud database
"""

import sqlite3
from datetime import datetime
import json

def view_appointments():
    try:
        # Connect to database
        conn = sqlite3.connect('calmcloud.db')
        cursor = conn.cursor()
        
        # Get all appointments with user details
        query = """
        SELECT 
            a.id,
            a.appointment_date,
            a.duration_minutes,
            a.status,
            a.notes,
            a.is_emergency,
            a.created_at,
            u1.full_name as student_name,
            u1.email as student_email,
            u2.full_name as counselor_name,
            u2.email as counselor_email
        FROM appointments a
        LEFT JOIN users u1 ON a.student_id = u1.id
        LEFT JOIN users u2 ON a.counselor_id = u2.id
        ORDER BY a.created_at DESC
        """
        
        cursor.execute(query)
        appointments = cursor.fetchall()
        
        print("=" * 80)
        print("📅 CALMCLOUD APPOINTMENT BOOKINGS")
        print("=" * 80)
        
        if not appointments:
            print("❌ No appointments found in database")
            print("\n💡 Appointments will appear here when users book through:")
            print("   • Frontend: appointments.html")
            print("   • API: POST /api/appointments/book-simple")
        else:
            print(f"📊 Total Appointments: {len(appointments)}")
            print("-" * 80)
            
            for apt in appointments:
                print(f"🆔 ID: {apt[0]}")
                print(f"📅 Date: {apt[1]}")
                print(f"⏱️  Duration: {apt[2]} minutes")
                print(f"📋 Status: {apt[3]}")
                print(f"👤 Student: {apt[7]} ({apt[8]})")
                print(f"👨‍⚕️ Counselor: {apt[9]} ({apt[10]})")
                print(f"📝 Notes: {apt[4] or 'None'}")
                print(f"🚨 Emergency: {'Yes' if apt[5] else 'No'}")
                print(f"🕐 Booked: {apt[6]}")
                print("-" * 80)
        
        # Get appointment statistics
        cursor.execute("SELECT status, COUNT(*) FROM appointments GROUP BY status")
        stats = cursor.fetchall()
        
        if stats:
            print("\n📈 APPOINTMENT STATISTICS:")
            for status, count in stats:
                print(f"   {status}: {count}")
        
        conn.close()
        
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    view_appointments()
