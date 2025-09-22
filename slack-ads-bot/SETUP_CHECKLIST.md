# Setup Checklist for Slack Google Ads Bot

Use this checklist to ensure your Slack Google Ads Bot is properly configured.

## ✅ Prerequisites

- [ ] Python 3.11+ installed
- [ ] Google Ads API access and credentials
- [ ] Google Sheets API access and service account
- [ ] Slack App created with bot token
- [ ] OpenAI API key for AI summaries

## ✅ Environment Setup

- [ ] Copy `env.example` to `.env`
- [ ] Fill in all required environment variables:
  - [ ] `SLACK_BOT_TOKEN` (starts with xoxb-)
  - [ ] `SLACK_SIGNING_SECRET`
  - [ ] `GOOGLE_ADS_DEVELOPER_TOKEN`
  - [ ] `GOOGLE_ADS_CLIENT_ID`
  - [ ] `GOOGLE_ADS_CLIENT_SECRET`
  - [ ] `GOOGLE_ADS_REFRESH_TOKEN`
  - [ ] `LOGIN_CUSTOMER_ID` (MCC ID, no dashes)
  - [ ] `SHEET_ID` (Google Sheet ID)
  - [ ] `OPENAI_API_KEY` (starts with sk-)

## ✅ Google Services Configuration

- [ ] Copy `google-ads.yaml.example` to `google-ads.yaml`
- [ ] Fill in Google Ads API credentials in `google-ads.yaml`
- [ ] Download Google service account JSON key as `service_account.json`
- [ ] Share Google Sheet with service account email (Viewer permissions)

## ✅ Google Sheet Setup

- [ ] Create Google Sheet named "Weekly Ads Bot Mapping"
- [ ] Add required columns:
  - [ ] `label` (company name for slash commands)
  - [ ] `customer_id` (Google Ads account ID, no dashes)
  - [ ] `slack_channel_id` (optional)
  - [ ] `currency_code` (e.g., AUD, USD)
  - [ ] `manager_slack_user_id` (optional)
- [ ] Add client data rows
- [ ] Test access with service account

## ✅ Slack App Configuration

- [ ] Create Slack App in your workspace
- [ ] Add Bot Token Scopes:
  - [ ] `commands`
  - [ ] `chat:write`
  - [ ] `channels:read`
  - [ ] `groups:read`
  - [ ] `channels:join`
- [ ] Create Slash Commands:
  - [ ] `/weekly` → `https://<YOUR_HOST>/slack/events`
  - [ ] `/fortnightly` → `https://<YOUR_HOST>/slack/events`
  - [ ] `/monthly` → `https://<YOUR_HOST>/slack/events`
  - [ ] `/history` → `https://<YOUR_HOST>/slack/events`

## ✅ Testing & Validation

- [ ] Run `python check_config.py` - all checks should pass
- [ ] Run `python test_helpers_standalone.py` - all tests should pass
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Start development server: `python start_dev.py`
- [ ] Expose with ngrok: `ngrok http 3000`
- [ ] Update Slack app URLs with ngrok URL
- [ ] Test slash commands in Slack

## ✅ Production Deployment (Optional)

- [ ] Deploy to Cloud Run, Heroku, or preferred platform
- [ ] Update Slack app URLs to production URLs
- [ ] Set up environment variables in production
- [ ] Test all functionality in production environment

## 🧪 Test Commands

Once everything is set up, test these commands in Slack:

```
/weekly Personalised Favours
/fortnightly Personalised Favours
/monthly Personalised Favours
/history Personalised Favours
```

## 🆘 Troubleshooting

### Common Issues:

1. **"Couldn't find company"**
   - Check company name in Google Sheet matches exactly
   - Verify service account has access to the sheet

2. **Google Ads API errors**
   - Verify credentials in `google-ads.yaml`
   - Check account access permissions
   - Ensure customer IDs are correct (no dashes)

3. **Slack command not responding**
   - Check bot token and signing secret
   - Verify slash command URLs are correct
   - Ensure bot has proper scopes

4. **Service account errors**
   - Verify `service_account.json` is valid
   - Check service account has access to Google Sheet
   - Ensure service account has Google Ads API access

### Getting Help:

- Check logs for detailed error messages
- Run `python check_config.py` to validate configuration
- Verify all environment variables are set correctly
- Test with a simple company name first

## 🎉 Success!

Once all items are checked off and tests pass, your Slack Google Ads Bot is ready to use! The bot will provide detailed performance reports and AI-powered change summaries for your agency's clients.