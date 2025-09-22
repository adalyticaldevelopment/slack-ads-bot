#!/usr/bin/env python3
"""
Configuration checker for the Slack Google Ads Bot
This script validates your setup before running the main application
"""

import os
import json
import yaml
from pathlib import Path

def check_env_vars():
    """Check environment variables"""
    print("🔍 Checking environment variables...")
    
    required_vars = {
        'SLACK_BOT_TOKEN': 'Slack Bot Token (starts with xoxb-)',
        'SLACK_SIGNING_SECRET': 'Slack Signing Secret',
        'GOOGLE_ADS_DEVELOPER_TOKEN': 'Google Ads Developer Token',
        'GOOGLE_ADS_CLIENT_ID': 'Google Ads Client ID',
        'GOOGLE_ADS_CLIENT_SECRET': 'Google Ads Client Secret',
        'GOOGLE_ADS_REFRESH_TOKEN': 'Google Ads Refresh Token',
        'LOGIN_CUSTOMER_ID': 'Google Ads MCC ID (no dashes)',
        'SHEET_ID': 'Google Sheet ID',
        'OPENAI_API_KEY': 'OpenAI API Key (starts with sk-)'
    }
    
    missing = []
    for var, description in required_vars.items():
        value = os.environ.get(var)
        if not value:
            missing.append(f"   - {var}: {description}")
        else:
            # Mask sensitive values
            if 'TOKEN' in var or 'SECRET' in var or 'KEY' in var:
                masked = value[:8] + "..." + value[-4:] if len(value) > 12 else "***"
                print(f"   ✅ {var}: {masked}")
            else:
                print(f"   ✅ {var}: {value}")
    
    if missing:
        print("   ❌ Missing variables:")
        for var in missing:
            print(var)
        return False
    
    return True

def check_google_ads_config():
    """Check Google Ads configuration file"""
    print("\n🔍 Checking Google Ads configuration...")
    
    config_file = Path("google-ads.yaml")
    if not config_file.exists():
        print("   ❌ google-ads.yaml not found")
        print("   💡 Copy google-ads.yaml.example to google-ads.yaml and fill in your credentials")
        return False
    
    try:
        with open(config_file, 'r') as f:
            config = yaml.safe_load(f)
        
        required_fields = ['developer_token', 'client_id', 'client_secret', 'refresh_token', 'login_customer_id']
        missing = []
        
        for field in required_fields:
            if not config.get(field):
                missing.append(field)
            else:
                if field in ['developer_token', 'client_secret', 'refresh_token']:
                    value = config[field]
                    masked = value[:8] + "..." + value[-4:] if len(value) > 12 else "***"
                    print(f"   ✅ {field}: {masked}")
                else:
                    print(f"   ✅ {field}: {config[field]}")
        
        if missing:
            print("   ❌ Missing fields in google-ads.yaml:")
            for field in missing:
                print(f"      - {field}")
            return False
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error reading google-ads.yaml: {e}")
        return False

def check_service_account():
    """Check service account JSON file"""
    print("\n🔍 Checking service account configuration...")
    
    service_file = Path("service_account.json")
    if not service_file.exists():
        print("   ❌ service_account.json not found")
        print("   💡 Download your Google service account JSON key and save as service_account.json")
        return False
    
    try:
        with open(service_file, 'r') as f:
            service_data = json.load(f)
        
        required_fields = ['type', 'project_id', 'private_key_id', 'private_key', 'client_email', 'client_id']
        missing = []
        
        for field in required_fields:
            if not service_data.get(field):
                missing.append(field)
            else:
                if field == 'private_key':
                    print(f"   ✅ {field}: [REDACTED]")
                elif field == 'client_email':
                    print(f"   ✅ {field}: {service_data[field]}")
                else:
                    print(f"   ✅ {field}: {service_data[field]}")
        
        if missing:
            print("   ❌ Missing fields in service_account.json:")
            for field in missing:
                print(f"      - {field}")
            return False
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error reading service_account.json: {e}")
        return False

def check_dependencies():
    """Check if required Python packages are installed"""
    print("\n🔍 Checking Python dependencies...")
    
    required_packages = [
        'flask', 'slack_bolt', 'gspread', 'google.ads.googleads', 
        'openai', 'google.auth', 'yaml'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package.replace('.', '_'))
            print(f"   ✅ {package}")
        except ImportError:
            missing.append(package)
            print(f"   ❌ {package}")
    
    if missing:
        print("\n   💡 Install missing packages with: pip install -r requirements.txt")
        return False
    
    return True

def main():
    """Main configuration check"""
    print("🔧 Slack Google Ads Bot - Configuration Checker")
    print("=" * 50)
    
    checks = [
        check_env_vars,
        check_google_ads_config,
        check_service_account,
        check_dependencies
    ]
    
    all_passed = True
    for check in checks:
        if not check():
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 All configuration checks passed!")
        print("✅ Your setup is ready to run the Slack Google Ads Bot")
        print("\n💡 Next steps:")
        print("   1. Run: python start_dev.py")
        print("   2. In another terminal: ngrok http 3000")
        print("   3. Update your Slack app URLs with the ngrok URL")
    else:
        print("❌ Configuration issues found")
        print("🔧 Please fix the issues above before running the application")
    
    return all_passed

if __name__ == "__main__":
    main()