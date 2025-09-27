#!/usr/bin/env python3
"""
AI Service Setup Script for CalmCloud
This script helps configure AI providers for the chatbot.
"""

import os
import sys
from pathlib import Path

def create_env_file():
    """Create .env file with AI configuration"""
    backend_dir = Path(__file__).parent
    env_file = backend_dir / ".env"
    env_example = backend_dir / ".env.example"
    
    if env_file.exists():
        print("📄 .env file already exists")
        response = input("Do you want to update it? (y/n): ").lower().strip()
        if response != 'y':
            return
    
    # Copy from example if it doesn't exist
    if not env_file.exists() and env_example.exists():
        with open(env_example, 'r') as f:
            content = f.read()
        with open(env_file, 'w') as f:
            f.write(content)
        print("✅ Created .env file from example")
    
    return env_file

def configure_openai():
    """Configure OpenAI API"""
    print("\n🤖 OpenAI Configuration")
    print("=" * 40)
    
    api_key = input("Enter your OpenAI API key: ").strip()
    if not api_key:
        print("❌ No API key provided, skipping OpenAI")
        return None
    
    model = input("Enter OpenAI model (default: gpt-3.5-turbo): ").strip()
    if not model:
        model = "gpt-3.5-turbo"
    
    return {
        "OPENAI_API_KEY": api_key,
        "OPENAI_MODEL": model
    }

def configure_anthropic():
    """Configure Anthropic Claude API"""
    print("\n🧠 Anthropic Configuration")
    print("=" * 40)
    
    response = input("Do you want to configure Anthropic Claude? (y/n): ").lower().strip()
    if response != 'y':
        return None
    
    api_key = input("Enter your Anthropic API key: ").strip()
    if not api_key:
        print("❌ No API key provided, skipping Anthropic")
        return None
    
    model = input("Enter Anthropic model (default: claude-3-sonnet-20240229): ").strip()
    if not model:
        model = "claude-3-sonnet-20240229"
    
    return {
        "ANTHROPIC_API_KEY": api_key,
        "ANTHROPIC_MODEL": model
    }

def configure_gemini():
    """Configure Google Gemini API"""
    print("\n💎 Google Gemini Configuration")
    print("=" * 40)
    
    response = input("Do you want to configure Google Gemini? (y/n): ").lower().strip()
    if response != 'y':
        return None
    
    api_key = input("Enter your Gemini API key: ").strip()
    if not api_key:
        print("❌ No API key provided, skipping Gemini")
        return None
    
    model = input("Enter Gemini model (default: gemini-pro): ").strip()
    if not model:
        model = "gemini-pro"
    
    return {
        "GEMINI_API_KEY": api_key,
        "GEMINI_MODEL": model
    }

def update_env_file(env_file, config):
    """Update .env file with new configuration"""
    if not env_file.exists():
        print("❌ .env file not found")
        return
    
    # Read existing content
    with open(env_file, 'r') as f:
        lines = f.readlines()
    
    # Update or add configuration
    updated_lines = []
    config_keys = set(config.keys())
    
    for line in lines:
        if '=' in line and not line.strip().startswith('#'):
            key = line.split('=')[0].strip()
            if key in config:
                updated_lines.append(f"{key}={config[key]}\n")
                config_keys.remove(key)
            else:
                updated_lines.append(line)
        else:
            updated_lines.append(line)
    
    # Add any remaining configuration
    for key in config_keys:
        updated_lines.append(f"{key}={config[key]}\n")
    
    # Write back to file
    with open(env_file, 'w') as f:
        f.writelines(updated_lines)
    
    print(f"✅ Updated .env file with {len(config)} configuration items")

def test_ai_service():
    """Test AI service configuration"""
    print("\n🧪 Testing AI Service Configuration")
    print("=" * 40)
    
    try:
        # Import and test the AI service
        sys.path.insert(0, str(Path(__file__).parent))
        from ai_service import ai_service
        
        if not ai_service.providers:
            print("❌ No AI providers configured")
            return False
        
        print(f"✅ Found {len(ai_service.providers)} AI provider(s):")
        for name in ai_service.providers.keys():
            print(f"   • {name}")
        
        print(f"✅ Default provider: {ai_service.default_provider}")
        
        # Test a simple response
        print("\n🔄 Testing AI response generation...")
        import asyncio
        
        async def test_response():
            response = await ai_service.generate_response("Hello, how are you?")
            return response
        
        response = asyncio.run(test_response())
        
        if response.error:
            print(f"⚠️  AI response generated with error: {response.error}")
            print(f"📝 Response: {response.content[:100]}...")
        else:
            print(f"✅ AI response generated successfully!")
            print(f"📝 Provider: {response.provider}, Model: {response.model}")
            print(f"📝 Response preview: {response.content[:100]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing AI service: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 CalmCloud AI Service Setup")
    print("=" * 50)
    print("This script will help you configure AI providers for your chatbot.")
    print("You'll need API keys from the providers you want to use.\n")
    
    # Create or update .env file
    env_file = create_env_file()
    if not env_file:
        print("❌ Could not create .env file")
        return
    
    # Collect configuration
    config = {}
    
    # OpenAI (required)
    openai_config = configure_openai()
    if openai_config:
        config.update(openai_config)
        config["DEFAULT_AI_PROVIDER"] = "openai"
    
    # Anthropic (optional)
    anthropic_config = configure_anthropic()
    if anthropic_config:
        config.update(anthropic_config)
        if "DEFAULT_AI_PROVIDER" not in config:
            config["DEFAULT_AI_PROVIDER"] = "anthropic"
    
    # Gemini (optional)
    gemini_config = configure_gemini()
    if gemini_config:
        config.update(gemini_config)
        if "DEFAULT_AI_PROVIDER" not in config:
            config["DEFAULT_AI_PROVIDER"] = "gemini"
    
    if not config:
        print("❌ No AI providers configured. Please provide at least one API key.")
        return
    
    # Update .env file
    update_env_file(env_file, config)
    
    # Test configuration
    print("\n" + "=" * 50)
    test_success = test_ai_service()
    
    print("\n" + "=" * 50)
    if test_success:
        print("🎉 AI Service setup completed successfully!")
        print("\n📋 Next steps:")
        print("1. Restart your FastAPI server to load the new configuration")
        print("2. Test the chatbot in your web application")
        print("3. Monitor the server logs for AI response generation")
        print("\n💡 Tips:")
        print("• You can change the default provider in your .env file")
        print("• Add multiple providers for redundancy")
        print("• Monitor your API usage and costs")
    else:
        print("⚠️  Setup completed with warnings. Check the configuration and try again.")
    
    print(f"\n📁 Configuration saved to: {env_file}")

if __name__ == "__main__":
    main()
