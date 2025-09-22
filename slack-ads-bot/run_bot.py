#!/usr/bin/env python3
"""
Startup script for Slack Google Ads Bot
Properly loads environment variables and starts the server
"""

from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Verify environment variables are loaded
print("🔧 Environment Check:")
print(f"✅ SLACK_BOT_TOKEN: {os.environ.get('SLACK_BOT_TOKEN', 'NOT FOUND')[:20]}...")
print(f"✅ SLACK_SIGNING_SECRET: {os.environ.get('SLACK_SIGNING_SECRET', 'NOT FOUND')[:20]}...")
print(f"✅ GOOGLE_ADS_DEVELOPER_TOKEN: {os.environ.get('GOOGLE_ADS_DEVELOPER_TOKEN', 'NOT FOUND')[:20]}...")
print(f"✅ SHEET_ID: {os.environ.get('SHEET_ID', 'NOT FOUND')[:20]}...")
print(f"✅ OPENAI_API_KEY: {os.environ.get('OPENAI_API_KEY', 'NOT FOUND')[:20]}...")

print("\n🚀 Starting Slack Google Ads Bot...")

# Import and run the app
if __name__ == "__main__":
    from app import flask_app
    port = int(os.environ.get("PORT", 3000))
    flask_app.run(host="0.0.0.0", port=port, debug=True)