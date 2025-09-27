#!/usr/bin/env python3
"""
Detailed view of chat sessions and messages in the database
"""

import sqlite3
import json
from datetime import datetime

def view_detailed_chat_data():
    try:
        conn = sqlite3.connect('calmcloud.db')
        cursor = conn.cursor()
        
        print("=" * 80)
        print("💬 DETAILED CHAT SESSIONS & MESSAGES VIEW")
        print("=" * 80)
        
        # Get all chat sessions with user details
        cursor.execute("""
            SELECT 
                cs.id,
                cs.session_id,
                cs.user_id,
                cs.messages,
                cs.is_active,
                cs.created_at,
                cs.updated_at,
                u.full_name,
                u.email,
                u.role
            FROM chat_sessions cs
            JOIN users u ON cs.user_id = u.id
            ORDER BY cs.created_at DESC
        """)
        
        sessions = cursor.fetchall()
        
        if not sessions:
            print("❌ No chat sessions found in database")
            print("\nThis means:")
            print("1. No users have started AI chat conversations yet")
            print("2. The chat feature hasn't been used")
            print("3. Sessions may have been deleted")
            conn.close()
            return
        
        print(f"📊 Found {len(sessions)} chat sessions in database")
        print("\n" + "=" * 80)
        
        for i, session in enumerate(sessions, 1):
            (session_db_id, session_id, user_id, messages_json, is_active, 
             created_at, updated_at, user_name, email, role) = session
            
            print(f"\n🗨️  CHAT SESSION #{i}")
            print(f"Session ID: {session_id}")
            print(f"Database ID: {session_db_id}")
            print(f"User: {user_name} ({email}) - {role}")
            print(f"Status: {'🟢 Active' if is_active else '🔴 Inactive'}")
            print(f"Created: {created_at}")
            print(f"Updated: {updated_at}")
            
            # Parse and display messages
            if messages_json:
                try:
                    messages = json.loads(messages_json)
                    print(f"💬 Messages: {len(messages)} total")
                    
                    if messages:
                        print("\n📝 Message History:")
                        print("-" * 60)
                        
                        for msg_idx, message in enumerate(messages, 1):
                            sender = "👤 User" if message.get('is_user') else "🤖 AI Assistant"
                            timestamp = message.get('timestamp', 'No timestamp')
                            content = message.get('message', 'No content')
                            
                            # Format timestamp
                            try:
                                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                                formatted_time = dt.strftime('%Y-%m-%d %H:%M:%S')
                            except:
                                formatted_time = timestamp
                            
                            print(f"[{msg_idx}] {sender} - {formatted_time}")
                            
                            # Word wrap long messages
                            if len(content) > 70:
                                words = content.split()
                                lines = []
                                current_line = []
                                current_length = 0
                                
                                for word in words:
                                    if current_length + len(word) + 1 <= 70:
                                        current_line.append(word)
                                        current_length += len(word) + 1
                                    else:
                                        if current_line:
                                            lines.append(' '.join(current_line))
                                        current_line = [word]
                                        current_length = len(word)
                                
                                if current_line:
                                    lines.append(' '.join(current_line))
                                
                                for line in lines:
                                    print(f"    {line}")
                            else:
                                print(f"    {content}")
                            
                            print()
                    else:
                        print("📭 No messages in this session")
                        
                except json.JSONDecodeError as e:
                    print(f"❌ Error parsing messages JSON: {e}")
                    print(f"Raw JSON: {messages_json[:100]}...")
            else:
                print("📭 No messages stored")
            
            print("=" * 80)
        
        # Summary statistics
        cursor.execute("SELECT COUNT(*) FROM chat_sessions WHERE is_active = 1")
        active_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM chat_sessions WHERE is_active = 0")
        inactive_count = cursor.fetchone()[0]
        
        # Count total messages across all sessions
        total_messages = 0
        user_messages = 0
        ai_messages = 0
        
        for session in sessions:
            messages_json = session[3]  # messages column
            if messages_json:
                try:
                    messages = json.loads(messages_json)
                    total_messages += len(messages)
                    for msg in messages:
                        if msg.get('is_user'):
                            user_messages += 1
                        else:
                            ai_messages += 1
                except:
                    pass
        
        print(f"\n📈 SUMMARY STATISTICS:")
        print(f"   Total Sessions: {len(sessions)}")
        print(f"   Active Sessions: {active_count}")
        print(f"   Inactive Sessions: {inactive_count}")
        print(f"   Total Messages: {total_messages}")
        print(f"   User Messages: {user_messages}")
        print(f"   AI Messages: {ai_messages}")
        
        if total_messages > 0:
            avg_messages = total_messages / len(sessions)
            print(f"   Average Messages per Session: {avg_messages:.1f}")
        
        conn.close()
        
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    view_detailed_chat_data()
