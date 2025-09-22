#!/usr/bin/env python3
"""
Script to check what's currently in the Google Sheet
"""
import os
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

# Now import the GoogleSheetsClient
from app import GoogleSheetsClient

def main():
    print("🔍 Checking Google Sheet contents...")
    
    try:
        sheets_client = GoogleSheetsClient()
        
        if not sheets_client.sheet:
            print("❌ Google Sheets client not initialized")
            return
            
        # Get all records from the sheet
        records = sheets_client.sheet.get_all_records()
        
        print(f"\n📊 Found {len(records)} records in the sheet:")
        print("-" * 50)
        
        if not records:
            print("📝 Sheet is empty! You need to add client data.")
            print("\n📋 Required columns:")
            print("Label | Client ID | Client Name | Account Name")
            print("-" * 50)
            print("Example:")
            print("Lokolash | 1234567890 | Lokolash Pty Ltd | Lokolash Main Account")
        else:
            for i, record in enumerate(records, 1):
                print(f"{i}. {record}")
                
        # Get all available labels
        labels = sheets_client.get_all_labels()
        print(f"\n🏷️  Available client labels: {labels}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()