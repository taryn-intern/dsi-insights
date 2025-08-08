
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
from notifier import Notifier

if __name__ == "__main__":
    summary = "Test notification: The feedback dashboard has been updated."
    dashboard_url = "https://msit.powerbi.com/groups/me/reports/07eb79c4-ba58-44ce-8690-f53b8f4bf48a?ctid=72f988bf-86f1-41af-91ab-2d7cd011db47&pbi_source=linkShare"
    notifier = Notifier()
    try:
        notifier.send_teams_notification(summary, dashboard_url)
        print("Notification sent successfully.")
    except Exception as e:
        print(f"Failed to send notification: {e}")
