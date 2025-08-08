
import pandas as pd
import os
import json
from datetime import datetime
from typing import Optional

class Exporter:
    def __init__(self, export_dir: str = None):
        # Default to a OneDrive/SharePoint synced folder for Power BI integration
        if export_dir is None:
            # Use the user's actual OneDrive PowerBIExports folder
            export_dir = r"C:\Users\t-woutaryn\OneDrive - Microsoft\PowerBIExports"
        self.export_dir = export_dir
        os.makedirs(self.export_dir, exist_ok=True)

    def export_csv(self, df: pd.DataFrame, base_filename: str = "feedback_changes", timestamp: Optional[str] = None) -> str:
        if timestamp is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{base_filename}_{timestamp}.csv"
        path = os.path.join(self.export_dir, filename)
        df.to_csv(path, index=False)
        return path

    def export_json(self, df: pd.DataFrame, base_filename: str = "feedback_changes", timestamp: Optional[str] = None) -> str:
        if timestamp is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{base_filename}_{timestamp}.json"
        path = os.path.join(self.export_dir, filename)
        df.to_json(path, orient="records", indent=2, force_ascii=False)
        return path

    def export(self, df: pd.DataFrame, formats=("csv", "json"), base_filename: str = "feedback_changes") -> dict:
        """Export DataFrame in multiple formats. Returns dict of format: path."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results = {}
        if "csv" in formats:
            results["csv"] = self.export_csv(df, base_filename, timestamp)
        if "json" in formats:
            results["json"] = self.export_json(df, base_filename, timestamp)
        return results

    # Placeholder for Power BI/SharePoint integration
    def push_to_powerbi(self, df: pd.DataFrame):
        # Implement Power BI API integration here
        raise NotImplementedError("Power BI export not implemented.")

    def push_to_sharepoint(self, df: pd.DataFrame):
        # Implement SharePoint API integration here
        raise NotImplementedError("SharePoint export not implemented.")

if __name__ == "__main__":
    # Example usage
    df = pd.DataFrame([
        {"Category": "Feature Request", "Feedback": "Add export button", "Count": 3, "Customer": ["A", "B", "D"], "Rationale": "Now requested by three customers.", "Change Type": "Increased Mentions"},
        {"Category": "UX Improvement", "Feedback": "Improve dashboard", "Count": 1, "Customer": ["E"], "Rationale": "E wants a better dashboard.", "Change Type": "New Feedback"}
    ])
    exporter = Exporter()
    paths = exporter.export(df)
    print("Exported files:", paths)
