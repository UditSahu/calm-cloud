#!/usr/bin/env python3
"""
Fix Gemini API implementation
"""

import asyncio
import httpx

async def test_gemini_api():
    """Test the correct Gemini API format"""
    
    api_key = "AIzaSyAp6Wy3P3375sndCJPCErjZLD37qIsM7z0"
    model = "gemini-1.5-flash"  # Updated to correct model name
    
    print("🔧 Testing Correct Gemini API Format")
    print("=" * 50)
    
    # Correct Gemini API format
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    
    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": "You are a compassionate AI mental health assistant for college students. A student says: 'I'm feeling stressed about my exams.' Please provide a supportive response with practical advice."
                    }
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.7,
            "topK": 40,
            "topP": 0.95,
            "maxOutputTokens": 500,
        }
    }
    
    print(f"🌐 URL: {url}")
    print(f"📦 Payload structure: {list(payload.keys())}")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                url,
                headers={"Content-Type": "application/json"},
                json=payload,
                timeout=30.0
            )
            
            print(f"📊 Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print("✅ Success!")
                
                if "candidates" in data and len(data["candidates"]) > 0:
                    content = data["candidates"][0]["content"]["parts"][0]["text"]
                    print(f"📝 Response: {content[:200]}...")
                    return True
                else:
                    print("❌ No candidates in response")
                    print(f"📄 Full response: {data}")
                    return False
            else:
                print(f"❌ API Error: {response.status_code}")
                print(f"📄 Response: {response.text}")
                return False
                
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False

async def main():
    success = await test_gemini_api()
    
    if success:
        print("\n🎉 Gemini API test successful!")
        print("Now I'll update the AI service with the correct implementation.")
    else:
        print("\n⚠️ Gemini API test failed. Check the API key or endpoint.")

if __name__ == "__main__":
    asyncio.run(main())
