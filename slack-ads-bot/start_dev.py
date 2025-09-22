#!/usr/bin/env python3
"""
Development startup script for the Slack Google Ads Bot
This script helps set up the environment and start the development server
"""

import os
import sys
from pathlib import Path

def check_environment():
    """Check if required environment variables are set"""
    required_vars = [
        'SLACK_BOT_TOKEN',
        'SLACK_SIGNING_SECRET',
        'GOOGLE_ADS_DEVELOPER_TOKEN',
        'GOOGLE_ADS_CLIENT_ID',
        'GOOGLE_ADS_CLIENT_SECRET',
        'GOOGLE_ADS_REFRESH_TOKEN',
        'LOGIN_CUSTOMER_ID',
        'SHEET_ID',
        'OPENAI_API_KEY'
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.environ.get(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\nPlease set these variables in your .env file or environment.")
        return False
    
    print("✅ All required environment variables are set")
    return True

def check_files():
    """Check if required files exist"""
    required_files = [
        'google-ads.yaml',
        'service_account.json'
    ]
    
    missing_files = []
    for file in required_files:
        if not Path(file).exists():
            missing_files.append(file)
    
    if missing_files:
        print("❌ Missing required files:")
        for file in missing_files:
            print(f"   - {file}")
        print("\nPlease create these files:")
        print("   - Copy google-ads.yaml.example to google-ads.yaml and fill in your credentials")
        print("   - Download your Google service account JSON key as service_account.json")
        return False
    
    print("✅ All required files are present")
    return True

def load_env_file():
    """Load environment variables from .env file"""
    try:
        from dotenv import load_dotenv
        load_dotenv()
        print("✅ Loaded environment variables from .env file")
    except ImportError:
        print("⚠️  python-dotenv not installed, using system environment variables")
    except Exception as e:
        print(f"⚠️  Could not load .env file: {e}")

def main():
    """Main startup function"""
    print("🚀 Starting Slack Google Ads Bot Development Server")
    print("=" * 50)
    
    # Load environment variables
    load_env_file()
    
    # Check requirements
    if not check_environment():
        sys.exit(1)
    
    if not check_files():
        sys.exit(1)
    
    print("\n🎉 All checks passed! Starting the Flask server...")
    print("📡 Server will be available at http://localhost:3000")
    print("🔗 Use ngrok to expose your local server for Slack integration")
    print("💡 Run: ngrok http 3000")
    print("\n" + "=" * 50)
    
    # Import and run the app
    try:
        from app import flask_app
        port = int(os.environ.get("PORT", 3000))
        flask_app.run(host="0.0.0.0", port=port, debug=True)
    except Exception as e:
        print(f"❌ Error starting the application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()