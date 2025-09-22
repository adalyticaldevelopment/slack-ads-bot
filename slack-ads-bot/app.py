"""
Slack App for Google Ads Performance Reporting
Implements slash commands for weekly/fortnightly/monthly metrics and change history
"""

import os
import json
import logging
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Dict, List, Optional, Tuple

import gspread
from google.auth.exceptions import GoogleAuthError
from google.ads.googleads.client import GoogleAdsClient
from google.ads.googleads.errors import GoogleAdsException
# Google Ads imports will be handled within the methods to avoid import issues
import openai
from slack_bolt import App
from slack_bolt.adapter.flask import SlackRequestHandler
from flask import Flask, request, jsonify

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
flask_app = Flask(__name__)

# Initialize Slack app
slack_app = App(
    token=os.environ.get("SLACK_BOT_TOKEN"),
    signing_secret=os.environ.get("SLACK_SIGNING_SECRET")
)

# Configure OpenAI
openai.api_key = os.environ.get("OPENAI_API_KEY")

class GoogleAdsReporter:
    """Main class for handling Google Ads API operations"""
    
    def __init__(self):
        self.client = None
        self._init_google_ads_client()
    
    def _init_google_ads_client(self):
        """Initialize Google Ads API client"""
        try:
            # Use the correct path to google-ads.yaml
            config_path = os.path.join(os.path.dirname(__file__), 'google-ads.yaml')
            self.client = GoogleAdsClient.load_from_storage(config_path)
            logger.info("Google Ads client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Google Ads client: {e}")
            raise
    
    def get_customer_metrics(self, customer_id: str, start_date: str, end_date: str) -> Dict:
        """Get aggregated metrics for a customer in the specified date range"""
        try:
            ga_service = self.client.get_service("GoogleAdsService")
            
            query = """
                SELECT
                    metrics.cost_micros,
                    metrics.impressions,
                    metrics.clicks,
                    metrics.conversions,
                    metrics.conversions_value
                FROM campaign
                WHERE segments.date DURING LAST_7_DAYS
            """
            
            # Use customer_id with proper formatting
            formatted_customer_id = f"customers/{customer_id}"
            response = ga_service.search(customer_id=formatted_customer_id, query=query)
            
            # Aggregate metrics across all rows
            total_cost_micros = 0
            total_impressions = 0
            total_clicks = 0
            total_conversions = 0
            total_conversions_value = 0
            
            row_count = 0
            for row in response:
                total_cost_micros += row.metrics.cost_micros
                total_impressions += row.metrics.impressions
                total_clicks += row.metrics.clicks
                total_conversions += row.metrics.conversions
                total_conversions_value += row.metrics.conversions_value
                row_count += 1
            
            logger.info(f"Retrieved {row_count} campaign rows for customer {customer_id}")
            
            return {
                'cost_micros': total_cost_micros,
                'impressions': total_impressions,
                'clicks': total_clicks,
                'conversions': total_conversions,
                'conversions_value': total_conversions_value
            }
            
        except GoogleAdsException as e:
            logger.error(f"Google Ads API error: {e}")
            raise
    
    def get_top_product(self, customer_id: str, start_date: str, end_date: str) -> Optional[Dict]:
        """Get top performing product from Shopping/PMax campaigns"""
        try:
            ga_service = self.client.get_service("GoogleAdsService")
            
            # Try shopping_performance_view first
            query = f"""
                SELECT
                    segments.product_item_id,
                    segments.product_title,
                    metrics.clicks,
                    metrics.cost_micros,
                    metrics.conversions,
                    metrics.conversions_value
                FROM shopping_performance_view
                WHERE segments.date BETWEEN '{start_date}' AND '{end_date}'
                ORDER BY metrics.conversions DESC
                LIMIT 1
            """
            
            # Format customer_id correctly for Google Ads API
            formatted_customer_id = f"customers/{customer_id}"
            response = ga_service.search(customer_id=formatted_customer_id, query=query)
            
            for row in response:
                if row.metrics.conversions > 0:
                    return {
                        'product_title': row.segments.product_title,
                        'conversions': row.metrics.conversions,
                        'cost_micros': row.metrics.cost_micros,
                        'conversions_value': row.metrics.conversions_value
                    }
            
            return None
            
        except GoogleAdsException as e:
            logger.warning(f"Shopping performance view not available: {e}")
            # Fallback: try to get top campaign instead
            try:
                query = f"""
                    SELECT
                        campaign.name,
                        metrics.clicks,
                        metrics.cost_micros,
                        metrics.conversions,
                        metrics.conversions_value
                    FROM campaign
                    WHERE segments.date BETWEEN '{start_date}' AND '{end_date}'
                    ORDER BY metrics.conversions DESC
                    LIMIT 1
                """
                
                # Format customer_id correctly for Google Ads API
                formatted_customer_id = f"customers/{customer_id}"
                response = ga_service.search(customer_id=formatted_customer_id, query=query)
                
                for row in response:
                    if row.metrics.conversions > 0:
                        return {
                            'product_title': row.campaign.name,
                            'conversions': row.metrics.conversions,
                            'cost_micros': row.metrics.cost_micros,
                            'conversions_value': row.metrics.conversions_value
                        }
                
                return None
                
            except GoogleAdsException as e2:
                logger.error(f"Error getting top campaign: {e2}")
                return None
    
    def get_change_events(self, customer_id: str) -> List[Dict]:
        """Get change events for the last 14 days"""
        try:
            ga_service = self.client.get_service("GoogleAdsService")
            
            query = """
                SELECT
                    change_event.change_date_time,
                    change_event.change_resource_type,
                    change_event.change_resource_name,
                    change_event.resource_change_operation,
                    change_event.user_email,
                    change_event.client_type,
                    change_event.changed_fields,
                    change_event.old_resource,
                    change_event.new_resource
                FROM change_event
                WHERE change_event.change_date_time DURING LAST_14_DAYS
                LIMIT 2000
            """
            
            # Format customer_id correctly for Google Ads API
            formatted_customer_id = f"customers/{customer_id}"
            response = ga_service.search(customer_id=formatted_customer_id, query=query)
            
            events = []
            for row in response:
                event = {
                    'change_date_time': row.change_event.change_date_time,
                    'change_resource_type': row.change_event.change_resource_type.name,
                    'change_resource_name': row.change_event.change_resource_name,
                    'resource_change_operation': row.change_event.resource_change_operation.name,
                    'user_email': row.change_event.user_email,
                    'client_type': row.change_event.client_type.name,
                    'changed_fields': list(row.change_event.changed_fields),
                    'old_resource': str(row.change_event.old_resource)[:500] if row.change_event.old_resource else None,
                    'new_resource': str(row.change_event.new_resource)[:500] if row.change_event.new_resource else None
                }
                events.append(event)
            
            return events
            
        except GoogleAdsException as e:
            logger.error(f"Error getting change events: {e}")
            return []

class GoogleSheetsClient:
    """Client for Google Sheets operations"""
    
    def __init__(self):
        self.gc = None
        self.sheet = None
        # Don't initialize immediately to avoid blocking app startup
        # self._init_client()
    
    def _init_client(self):
        """Initialize Google Sheets client using OAuth2"""
        try:
            # Use OAuth2 credentials instead of service account
            from google.auth.transport.requests import Request
            from google_auth_oauthlib.flow import InstalledAppFlow
            from google.oauth2.credentials import Credentials
            from google.auth import default
            
            credentials = None
            token_path = 'google_sheets_token.json'

            # Check if token.json exists (stores user's access and refresh tokens)
            if os.path.exists(token_path):
                logger.info("Found existing token file")
                credentials = Credentials.from_authorized_user_file(token_path, ['https://www.googleapis.com/auth/spreadsheets'])

            # If there are no (valid) credentials available, let the user log in.
            if not credentials or not credentials.valid:
                if credentials and credentials.expired and credentials.refresh_token:
                    logger.info("Refreshing expired credentials...")
                    credentials.refresh(Request())
                else:
                    logger.info("Starting OAuth2 flow...")
                    # Path to your client_secret.json file
                    client_secret_file = "/Users/jacksonwallace/Downloads/client_secret_655935883269-69683trkigrr1kig9ecgjcvrcd7h3amk.apps.googleusercontent.com.json"
                    
                    if not os.path.exists(client_secret_file):
                        logger.error(f"Client secret file not found: {client_secret_file}")
                        raise Exception("Client secret file not found")
                    
                    flow = InstalledAppFlow.from_client_secrets_file(
                        client_secret_file,
                        ['https://www.googleapis.com/auth/spreadsheets']
                    )
                    
                    # Use port 3001 to match the working configuration
                    logger.info(f"Starting OAuth2 flow on port 3001")
                    credentials = flow.run_local_server(port=3001)

                # Save the credentials for the next run
                with open(token_path, 'w') as token:
                    token.write(credentials.to_json())
                logger.info("Credentials saved to token file")
            
            self.gc = gspread.authorize(credentials)
            sheet_id = os.environ.get("SHEET_ID")
            sheet_name = os.environ.get("SHEET_NAME", "Sheet1")
            self.sheet = self.gc.open_by_key(sheet_id).worksheet(sheet_name)
            logger.info("Google Sheets client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Google Sheets client: {e}")
            # Don't raise the exception, just log it and continue
            self.gc = None
            self.sheet = None
    
    def _ensure_initialized(self):
        """Ensure the client is initialized"""
        if not self.sheet:
            logger.info("Initializing Google Sheets client...")
            self._init_client()
    
    def get_client_by_label(self, label: str) -> Optional[Dict]:
        """Get client data by label (case-insensitive)"""
        try:
            self._ensure_initialized()
            if not self.sheet:
                logger.error("Google Sheets client not initialized")
                return None
                
            # Get all records
            records = self.sheet.get_all_records()
            
            # Find matching label (case-insensitive)
            for record in records:
                if record.get('label', '').lower() == label.lower():
                    return record
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting client by label: {e}")
            return None
    
    def get_all_labels(self) -> List[str]:
        """Get all available client labels"""
        try:
            self._ensure_initialized()
            if not self.sheet:
                logger.error("Google Sheets client not initialized")
                return []
                
            records = self.sheet.get_all_records()
            return [record.get('label', '') for record in records if record.get('label')]
        except Exception as e:
            logger.error(f"Error getting all labels: {e}")
            return []

class DateHelper:
    """Helper class for date operations"""
    
    @staticmethod
    def get_date_range(days: int) -> Tuple[str, str]:
        """Get date range ending yesterday"""
        end_date = datetime.now() - timedelta(days=1)
        start_date = end_date - timedelta(days=days-1)
        
        return start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d")
    
    @staticmethod
    def format_date_range(start_date: str, end_date: str) -> str:
        """Format date range for display"""
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        
        if end_date == start_date:
            return start.strftime("%b %d, %Y")
        
        return f"{start.strftime('%b %d')} – {end.strftime('%b %d, %Y')}"

class NumberFormatter:
    """Helper class for number formatting"""
    
    @staticmethod
    def format_currency(micros: int, currency_code: str = "AUD") -> str:
        """Convert micros to formatted currency string"""
        amount = Decimal(micros) / Decimal(1_000_000)
        return f"{currency_code} {amount:,.2f}"
    
    @staticmethod
    def format_number(number: int) -> str:
        """Format number with thousands separators"""
        return f"{number:,}"
    
    @staticmethod
    def format_percentage(ctr: float) -> str:
        """Format percentage to 2 decimal places"""
        return f"{ctr:.2f}%"
    
    @staticmethod
    def calculate_ctr(clicks: int, impressions: int) -> float:
        """Calculate CTR percentage"""
        if impressions == 0:
            return 0.0
        return (clicks / impressions) * 100

class OpenAISummarizer:
    """Class for generating AI summaries of change events"""
    
    @staticmethod
    def summarize_changes(events: List[Dict], company_name: str) -> str:
        """Generate AI summary of change events"""
        if not events:
            return "• No significant changes detected in the last 14 days"
        
        # Prepare events for summarization
        event_summary = []
        for event in events[:50]:  # Limit to avoid token limits
            summary = f"- {event['change_resource_type']}: {event['change_resource_name']} - {event['resource_change_operation']}"
            if event['user_email']:
                summary += f" (by {event['user_email']})"
            event_summary.append(summary)
        
        prompt = f"""
        Summarize the following Google Ads account changes for {company_name} in the last 14 days.
        Provide 3-6 concise bullet points focusing on the most significant changes.
        Use plain English, avoid technical jargon, and don't include percentages.
        Focus on: budget changes, bidding adjustments, campaign status changes, 
        keyword/negative additions, asset updates, conversion setting changes, 
        audience modifications, and Performance Max adjustments.
        
        Changes to summarize:
        {chr(10).join(event_summary)}
        
        Format as bullet points starting with • 
        """
        
        try:
            response = openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that summarizes Google Ads account changes in plain English."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Error generating AI summary: {e}")
            return "• Unable to generate summary due to technical issues"

# Initialize services
try:
    ads_reporter = GoogleAdsReporter()
    sheets_client = GoogleSheetsClient()
except Exception as e:
    logger.error(f"Failed to initialize services: {e}")
    ads_reporter = None
    sheets_client = None

def handle_metrics_command(company: str, days: int, command_name: str):
    """Handle weekly/fortnightly/monthly commands"""
    try:
        # Get client data
        client_data = sheets_client.get_client_by_label(company)
        if not client_data:
            all_labels = sheets_client.get_all_labels()
            return f"Couldn't find '{company}'. Try one of: {', '.join(all_labels)}"
        
        customer_id = client_data.get('customer_id')
        currency_code = client_data.get('currency_code', 'AUD')
        
        if not customer_id:
            return f"No customer_id found for '{company}'"
        
        # Convert customer_id to string (Google Ads API expects string format)
        customer_id = str(customer_id)
        
        # Get date range
        start_date, end_date = DateHelper.get_date_range(days)
        
        logger.info(f"Getting metrics for customer {customer_id} from {start_date} to {end_date}")
        
        # Get metrics
        metrics = ads_reporter.get_customer_metrics(customer_id, start_date, end_date)
        
        # Get top product
        top_product = ads_reporter.get_top_product(customer_id, start_date, end_date)
        
        # Format metrics
        spend = NumberFormatter.format_currency(metrics['cost_micros'], currency_code)
        clicks = NumberFormatter.format_number(metrics['clicks'])
        ctr = NumberFormatter.format_percentage(NumberFormatter.calculate_ctr(metrics['clicks'], metrics['impressions']))
        conversions = NumberFormatter.format_number(metrics['conversions'])
        
        cost_per_conv = "N/A"
        if metrics['conversions'] > 0:
            cost_per_conv_micros = metrics['cost_micros'] / metrics['conversions']
            cost_per_conv = NumberFormatter.format_currency(cost_per_conv_micros, currency_code)
        
        conv_value = NumberFormatter.format_currency(metrics['conversions_value'], currency_code)
        
        roas = "N/A"
        if metrics['cost_micros'] > 0:
            roas_value = metrics['conversions_value'] / (metrics['cost_micros'] / 1_000_000)
            roas = f"{roas_value:.2f}x"
        
        # Build message
        date_range_str = DateHelper.format_date_range(start_date, end_date)
        period_name = {"7": "Week", "14": "Fortnight", "30": "Month"}.get(str(days), "Period")
        
        message = f"*{company} — Google Ads Summary*\n"
        message += f"📅 {period_name}: {date_range_str}\n\n"
        message += f"Spend: {spend}\n"
        message += f"Clicks: {clicks}\n"
        message += f"CTR: {ctr}\n"
        message += f"Conv: {conversions}\n"
        message += f"Cost/Conv: {cost_per_conv}\n"
        message += f"Conv Value: {conv_value}\n"
        message += f"ROAS: {roas}\n"
        
        if top_product:
            product_roas = "N/A"
            if top_product['cost_micros'] > 0:
                product_roas_value = top_product['conversions_value'] / (top_product['cost_micros'] / 1_000_000)
                product_roas = f"{product_roas_value:.1f}x"
            
            message += f"\n⭐ Top Product: {top_product['product_title']} — {top_product['conversions']} Conversions, ROAS {product_roas}"
        
        return message
        
    except Exception as e:
        logger.error(f"Error in {command_name}: {e}")
        return f"Error generating report: {str(e)}"

def handle_history_command(company: str):
    """Handle history command"""
    try:
        # Get client data
        client_data = sheets_client.get_client_by_label(company)
        if not client_data:
            all_labels = sheets_client.get_all_labels()
            return f"Couldn't find '{company}'. Try one of: {', '.join(all_labels)}"
        
        customer_id = client_data.get('customer_id')
        if not customer_id:
            return f"No customer_id found for '{company}'"
        
        # Convert customer_id to string (Google Ads API expects string format)
        customer_id = str(customer_id)
        
        # Get change events
        events = ads_reporter.get_change_events(customer_id)
        
        # Generate AI summary
        summary = OpenAISummarizer.summarize_changes(events, company)
        
        message = f"*{company} — Change history (last 14 days)*\n{summary}"
        
        return message
        
    except Exception as e:
        logger.error(f"Error in history command: {e}")
        return f"Error generating history: {str(e)}"

# Slack command handlers
@slack_app.command("/weekly")
def handle_weekly(ack, respond, command):
    ack()
    company = command.get('text', '').strip()
    if not company:
        respond("Please provide a company name. Usage: /weekly <company>")
        return
    
    result = handle_metrics_command(company, 7, "weekly")
    respond(result)

@slack_app.command("/fortnightly")
def handle_fortnightly(ack, respond, command):
    ack()
    company = command.get('text', '').strip()
    if not company:
        respond("Please provide a company name. Usage: /fortnightly <company>")
        return
    
    result = handle_metrics_command(company, 14, "fortnightly")
    respond(result)

@slack_app.command("/monthly")
def handle_monthly(ack, respond, command):
    ack()
    company = command.get('text', '').strip()
    if not company:
        respond("Please provide a company name. Usage: /monthly <company>")
        return
    
    result = handle_metrics_command(company, 30, "monthly")
    respond(result)

@slack_app.command("/history")
def handle_history(ack, respond, command):
    ack()
    company = command.get('text', '').strip()
    if not company:
        respond("Please provide a company name. Usage: /history <company>")
        return
    
    result = handle_history_command(company)
    respond(result)

# Flask handler
handler = SlackRequestHandler(slack_app)

@flask_app.route("/slack/events", methods=["POST"])
def slack_events():
    return handler.handle(request)

@flask_app.route("/health", methods=["GET"])
def health_check():
    return jsonify({"status": "healthy", "services": {
        "google_ads": ads_reporter is not None,
        "google_sheets": sheets_client is not None
    }})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 3000))
    flask_app.run(host="0.0.0.0", port=port, debug=True)