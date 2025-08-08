# Main agent workflow orchestrator

import os
import sys
import asyncio
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(__file__))
from kusto_client import KustoClientWrapper
from summarizer import Summarizer
from exporter import Exporter
from notifier import Notifier

def run_weekly_feedback_workflow():
    """
    End-to-end workflow:
    1. Pull data from Kusto
    2. Run prompt/analysis (Semantic Kernel)
    3. Export results
    4. Notify Teams with dashboard link
    """
    load_dotenv()
    try:
        print("[1/4] Pulling data from Kusto...")
        cluster = os.getenv("KUSTO_CLUSTER")
        database = os.getenv("KUSTO_DATABASE")
        query = os.getenv("KUSTO_FEEDBACK_QUERY", "FeedbackTable | project Customer, Feedback, Date")
        kusto = KustoClientWrapper(cluster, database)
        df = kusto.run_query(query)
        print(f"Pulled {len(df)} rows from Kusto.")
        print("Kusto DataFrame columns:", list(df.columns))
        print(df.head())
    except Exception as e:
        print(f"Failed at Kusto step: {e}")
        raise

    try:
        print("[2/4] Running prompt/analysis (Semantic Kernel)...")
        summarizer = Summarizer()
        # Defensive: check for required columns
        if 'Customer' not in df.columns or 'Feedback' not in df.columns:
            raise KeyError(f"DataFrame missing required columns. Columns present: {list(df.columns)}")
        notes = "\n".join(f"Customer: {row['Customer']}\nFeedback: {row['Feedback']}" for _, row in df.iterrows())
        summary_df = asyncio.run(summarizer.summarize(notes))
        print(f"Summarization complete. {len(summary_df)} summary rows generated.")
    except Exception as e:
        print(f"Failed at summarization step: {e}")
        raise

    try:
        print("[3/4] Exporting results...")
        exporter = Exporter()
        export_paths = exporter.export(summary_df)
        print(f"Exported files: {export_paths}")
    except Exception as e:
        print(f"Failed at export step: {e}")
        raise

    import pandas as pd
    try:
        print("[4/4] Notifying Teams with dashboard link and feedback table...")
        dashboard_url = os.getenv("POWERBI_DASHBOARD_URL", "https://msit.powerbi.com/groups/me/reports/07eb79c4-ba58-44ce-8690-f53b8f4bf48a?ctid=72f988bf-86f1-41af-91ab-2d7cd011db47&pbi_source=linkShare")
        summary_text = f"Feedback summary updated. Files: {export_paths}."
        # Sort summary_df by Priority first (P0 to P3), then by Count descending
        if 'Priority' in summary_df.columns and 'Count' in summary_df.columns:
            # Create priority order for sorting
            priority_order = {'P0': 0, 'P1': 1, 'P2': 2, 'P3': 3}
            summary_df['Priority_Order'] = summary_df['Priority'].map(priority_order)
            summary_df = summary_df.sort_values(by=['Priority_Order', 'Count'], ascending=[True, False])
            summary_df = summary_df.drop('Priority_Order', axis=1)
        elif 'Count' in summary_df.columns:
            summary_df = summary_df.sort_values(by='Count', ascending=False)
        notifier = Notifier()
        notifier.send_teams_notification(summary_df, dashboard_url, summary=summary_text)
        print("Teams notification sent.")
    except Exception as e:
        print(f"Failed at Teams notification step: {e}")
        raise

    print("Workflow complete. Data exported and notification sent.")
