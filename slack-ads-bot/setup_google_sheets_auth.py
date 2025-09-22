#!/usr/bin/env python3
"""
Setup Google Sheets authentication using OAuth2
This script will generate credentials for Google Sheets API access
"""

import os
import json
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth import default

# OAuth2 scopes for Google Sheets API
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

def setup_google_sheets_auth():
    """Setup Google Sheets authentication"""
    
    # Check if we have the client secret file
    client_secret_file = "/Users/jacksonwallace/Downloads/client_secret_655935883269-69683trkigrr1kig9ecgjcvrcd7h3amk.apps.googleusercontent.com.json"
    
    if not os.path.exists(client_secret_file):
        print("❌ Client secret file not found!")
        print(f"Expected location: {client_secret_file}")
        return None
    
    try:
        # Try to use default credentials first
        try:
            credentials, project = default()
            print("✅ Using default Google credentials")
            return credentials
        except:
            print("⚠️  Default credentials not available, using OAuth2 flow...")
            
            # Create the flow using the client secrets file
            flow = InstalledAppFlow.from_client_secrets_file(
                client_secret_file, 
                SCOPES
            )
            
            # Run the OAuth2 flow
            print("🌐 Opening browser for Google Sheets authorization...")
            print("Please authorize the application in your browser.")
            
            credentials = flow.run_local_server(port=3000)
            
            print("✅ Google Sheets authentication successful!")
            return credentials
            
    except Exception as e:
        print(f"❌ Error setting up Google Sheets authentication: {e}")
        return None

def test_sheets_access():
    """Test access to the Google Sheet"""
    try:
        import gspread
        
        credentials = setup_google_sheets_auth()
        if not credentials:
            return False
            
        # Authorize gspread with credentials
        gc = gspread.authorize(credentials)
        
        # Test access to the sheet
        sheet_id = "11hLMe-xMVCgY5JpEMcUeeTG4ysst08YlgnN2iClKRco"
        sheet = gc.open_by_key(sheet_id).sheet1
        
        # Try to read the first row
        first_row = sheet.row_values(1)
        print(f"✅ Successfully accessed Google Sheet!")
        print(f"📋 First row: {first_row}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing Google Sheets access: {e}")
        return False

if __name__ == "__main__":
    print("🔧 Setting up Google Sheets authentication...")
    if test_sheets_access():
        print("\n🎉 Google Sheets setup complete!")
        print("The bot can now access your Google Sheet.")
    else:
        print("\n❌ Google Sheets setup failed.")
        print("Please check the error messages above.")