# Slack Google Ads Bot

A Slack bot that integrates with Google Ads API to generate weekly performance reports for clients.

## 🚨 Current Issue

**Problem:** Getting persistent "GRPC target method can't be resolved" error on all Google Ads API calls.

**Error Details:**
- Error: 501 GRPC target method can't be resolved
- Status: StatusCode.UNIMPLEMENTED
- Method: /google.ads.googleads.v16.services.GoogleAdsService/Search

## 🔧 What's Been Tried

- ✅ Standard Access approved for developer token
- ✅ Multiple API versions (v13, v15, v16, v21, v22, v23)
- ✅ Correct MCC configuration (Manager account: 8398388042)
- ✅ Proper customer ID formatting (customers/6859341780)
- ✅ Stack Overflow solutions for MCC access
- ✅ Fresh OAuth2 tokens

## 📁 Project Structure

```
slack-ads-bot/
├── app.py                 # Main Flask application
├── run_bot.py            # Bot startup script
├── google-ads.yaml       # Google Ads API configuration (not in repo)
├── .env                  # Environment variables (not in repo)
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## 🚀 Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/slack-ads-bot.git
   cd slack-ads-bot
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure credentials:**
   - Copy `google-ads.yaml.example` to `google-ads.yaml`
   - Copy `.env.example` to `.env`
   - Add your actual credentials

4. **Run the bot:**
   ```bash
   python run_bot.py
   ```

## 🔍 Testing the Error

Run this simple test to reproduce the GRPC error:

```python
from google.ads.googleads.client import GoogleAdsClient

client = GoogleAdsClient.load_from_storage('google-ads.yaml')
ga_service = client.get_service("GoogleAdsService")
response = ga_service.search(customer_id="customers/6859341780", query="SELECT campaign.name FROM campaign LIMIT 1")
```

## 📊 Account Information

- **Manager Account ID:** 8398388042
- **Client Account ID:** 6859341780 (Lokolash)
- **Developer Token:** Has Standard Access (approved)
- **OAuth2:** Working (can initialize client successfully)

## 🎯 What We Need

A freelancer to:
1. Diagnose why the GRPC error persists across all API versions
2. Verify if it's an account linking/permissions issue
3. Test with Google Ads API Explorer to isolate the problem
4. Provide a working solution or identify the root cause
5. Help implement the fix in the existing codebase

## 💰 Budget

$50-150 for working solution

## 📞 Contact

Create an issue in this repository or contact via Upwork.