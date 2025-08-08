
import os
import requests
from dotenv import load_dotenv

class Notifier:
    def __init__(self, webhook_url: str = None):
        # Load webhook URL from .env if not provided
        if webhook_url is None:
            load_dotenv()
            webhook_url = os.getenv("TEAMS_WEBHOOK_URL")
        self.webhook_url = webhook_url

    def send_teams_notification(self, feedback_df, dashboard_url: str, summary: str = None):
        """
        Send a notification to Microsoft Teams channel via Incoming Webhook, including a feedback table.
        Args:
            feedback_df (pd.DataFrame): The feedback table to include in the message.
            dashboard_url (str): The URL to the dashboard.
            summary (str, optional): Optional summary text to include above the table.
        """
        import pandas as pd
        if not self.webhook_url:
            raise ValueError("Teams webhook URL not set.")
        if not isinstance(feedback_df, pd.DataFrame):
            raise ValueError("feedback_df must be a pandas DataFrame")
        # Convert DataFrame to Markdown table (Teams supports basic Markdown)
        table_md = feedback_df.to_markdown(index=False)
        text = (summary + "\n\n" if summary else "") + f"**Feedback Table:**\n\n" + f"```\n{table_md}\n```"
        message = {
            "@type": "MessageCard",
            "@context": "http://schema.org/extensions",
            "summary": "Dashboard Notification",
            "themeColor": "0076D7",
            "title": "Feedback Dashboard Update",
            "text": text,
            "potentialAction": [
                {
                    "@type": "OpenUri",
                    "name": "View Dashboard",
                    "targets": [
                        { "os": "default", "uri": dashboard_url }
                    ]
                }
            ]
        }
        response = requests.post(self.webhook_url, json=message)
        if response.status_code != 200:
            raise RuntimeError(f"Failed to send Teams notification: {response.status_code} {response.text}")
        return True
