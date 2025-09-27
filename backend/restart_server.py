#!/usr/bin/env python3
"""
Quick script to test if the appointment system is working after fixes
"""

import subprocess
import sys
import time
import requests
import json

def test_server_health():
    """Test if the server is running and responding"""
    try:
        response = requests.get("http://localhost:8000/docs", timeout=5)
        if response.status_code == 200:
            print("✅ Server is running and responding")
            return True
        else:
            print(f"⚠️  Server responded with status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Server is not running")
        return False
    except Exception as e:
        print(f"❌ Error checking server: {e}")
        return False

def test_appointments_endpoint():
    """Test the appointments endpoint"""
    try:
        response = requests.get("http://localhost:8000/api/appointments/counselors", timeout=5)
        print(f"📋 Counselors endpoint status: {response.status_code}")
        
        if response.status_code == 401:
            print("✅ Authentication working (401 expected without token)")
            return True
        elif response.status_code == 200:
            print("✅ Endpoint working")
            return True
        else:
            print(f"⚠️  Unexpected status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing endpoint: {e}")
        return False

def main():
    print("🏥 CalmCloud Appointment System Test")
    print("=" * 40)
    
    print("🔍 Checking server status...")
    if test_server_health():
        print("\n🧪 Testing appointments endpoint...")
        test_appointments_endpoint()
        
        print("\n✅ Server appears to be working!")
        print("\n📝 Next steps:")
        print("1. Open appointments.html in browser")
        print("2. Login with test credentials")
        print("3. Try booking an appointment")
        print("4. Check for the UserRole error")
        
    else:
        print("\n🚀 Starting server...")
        print("Run: python main.py")
        print("Then test again with: python restart_server.py")

if __name__ == "__main__":
    main()
