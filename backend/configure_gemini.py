#!/usr/bin/env python3
"""
Configure Gemini API for CalmCloud
"""

import os
from pathlib import Path

def configure_gemini_api():
    """Configure Gemini API in .env file"""
    backend_dir = Path(__file__).parent
    env_file = backend_dir / ".env"
    
    # Your Gemini API key
    gemini_api_key = "AIzaSyAp6Wy3P3375sndCJPCErjZLD37qIsM7z0"
    
    print("🔧 Configuring Gemini API for CalmCloud")
    print("=" * 50)
    
    # Read existing .env file
    if env_file.exists():
        with open(env_file, 'r') as f:
            lines = f.readlines()
    else:
        # Create from example
        env_example = backend_dir / ".env.example"
        if env_example.exists():
            with open(env_example, 'r') as f:
                lines = f.readlines()
        else:
            lines = []
    
    # Configuration to add/update
    config = {
        "GEMINI_API_KEY": gemini_api_key,
        "GEMINI_MODEL": "gemini-1.5-flash",
        "DEFAULT_AI_PROVIDER": "gemini",
        "AI_RESPONSE_MAX_TOKENS": "500",
        "AI_TEMPERATURE": "0.7"
    }
    
    # Update or add configuration
    updated_lines = []
    config_keys = set(config.keys())
    
    for line in lines:
        if '=' in line and not line.strip().startswith('#'):
            key = line.split('=')[0].strip()
            if key in config:
                updated_lines.append(f"{key}={config[key]}\n")
                config_keys.remove(key)
                print(f"✅ Updated {key}")
            else:
                updated_lines.append(line)
        else:
            updated_lines.append(line)
    
    # Add any remaining configuration
    if config_keys:
        updated_lines.append("\n# Gemini AI Configuration\n")
        for key in config_keys:
            updated_lines.append(f"{key}={config[key]}\n")
            print(f"✅ Added {key}")
    
    # Write back to file
    with open(env_file, 'w') as f:
        f.writelines(updated_lines)
    
    print(f"\n🎉 Gemini API configured successfully!")
    print(f"📁 Configuration saved to: {env_file}")
    
    return True

if __name__ == "__main__":
    configure_gemini_api()
