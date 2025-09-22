#!/usr/bin/env python3
"""
Script to generate Google Ads API refresh token
Run this script to get your refresh token for the Google Ads API
"""

import os
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow

# OAuth2 scopes for Google Ads API
SCOPES = ['https://www.googleapis.com/auth/adwords']

def generate_refresh_token():
    """Generate refresh token using OAuth2 flow"""
    
    # Check if we have the client secret file
    client_secret_file = "/Users/jacksonwallace/Downloads/client_secret_655935883269-69683trkigrr1kig9ecgjcvrcd7h3amk.apps.googleusercontent.com.json"
    
    if not os.path.exists(client_secret_file):
        print("❌ Client secret file not found!")
        print(f"Expected location: {client_secret_file}")
        print("Please make sure you downloaded the OAuth2 credentials JSON file.")
        return None
    
    try:
        # Create the flow using the client secrets file
        flow = InstalledAppFlow.from_client_secrets_file(
            client_secret_file, 
            SCOPES
        )
        
        # Run the OAuth2 flow
        print("🌐 Opening browser for Google OAuth2 authorization...")
        print("Please authorize the application in your browser.")
        
        # Use a specific port to avoid redirect URI issues
        credentials = flow.run_local_server(port=8080)
        
        # Extract the refresh token
        refresh_token = credentials.refresh_token
        
        print(f"\n✅ Refresh Token Generated Successfully!")
        print(f"Refresh Token: {refresh_token}")
        print("\n📋 Copy this refresh token and provide it to configure your bot.")
        
        return refresh_token
        
    except Exception as e:
        print(f"❌ Error generating refresh token: {e}")
        return None

if __name__ == "__main__":
    generate_refresh_token()