import pandas as pd
from typing import List, Dict

# Compares current and previous week’s tables
class ChangeTracker:
    def __init__(self):
        pass

    def track_changes(self, current: pd.DataFrame, previous: pd.DataFrame) -> pd.DataFrame:
        # Merge on Feedback and Category for precision
        merged = pd.merge(
            current,
            previous,
            on=["Feedback", "Category"],
            how="outer",
            suffixes=("_curr", "_prev"),
            indicator=True
        )
        changes = []
        for _, row in merged.iterrows():
            change_type = "Unchanged"
            count_curr = row.get("Count_curr", 0)
            count_prev = row.get("Count_prev", 0)
            # Robustly handle NaN and list for customers
            customers_curr_val = row.get("Customer_curr", None)
            if customers_curr_val is None or (isinstance(customers_curr_val, float) and pd.isna(customers_curr_val)):
                customers_curr = set()
            else:
                customers_curr = set(customers_curr_val) if isinstance(customers_curr_val, (list, set)) else set([customers_curr_val])

            customers_prev_val = row.get("Customer_prev", None)
            if customers_prev_val is None or (isinstance(customers_prev_val, float) and pd.isna(customers_prev_val)):
                customers_prev = set()
            else:
                customers_prev = set(customers_prev_val) if isinstance(customers_prev_val, (list, set)) else set([customers_prev_val])

            if row["_merge"] == "left_only":
                change_type = "New Feedback"
            elif row["_merge"] == "right_only":
                continue  # Feedback removed, skip
            else:
                if count_curr > count_prev:
                    change_type = "Increased Mentions"
                elif count_curr < count_prev:
                    change_type = "Decreased Mentions"
                elif customers_curr - customers_prev:
                    change_type = "New Customer Mention"

            changes.append({
                "Category": row["Category"],
                "Feedback": row["Feedback"],
                "Count": count_curr,
                "Customer": list(customers_curr),
                "Rationale": row.get("Rationale_curr", ""),
                "Change Type": change_type
            })
        return pd.DataFrame(changes)

    def summarize_changes(self, changes: pd.DataFrame) -> str:
        summary = []
        summary.append(f"{(changes['Change Type'] == 'New Feedback').sum()} new feedback items added")
        summary.append(f"{(changes['Change Type'] == 'Increased Mentions').sum()} items increased in priority")
        summary.append(f"{(changes['Change Type'] == 'Decreased Mentions').sum()} items decreased in priority")
        summary.append(f"{(changes['Change Type'] == 'New Customer Mention').sum()} new customer mentions")
        return ", ".join(summary)

if __name__ == "__main__":
    # Example previous week data
    prev = pd.DataFrame([
        {"Category": "Feature Request", "Feedback": "Add export button", "Count": 2, "Customer": ["A", "B"], "Rationale": "Requested by two customers."},
        {"Category": "Bug Report", "Feedback": "Fix login bug", "Count": 1, "Customer": ["C"], "Rationale": "Login fails for C."}
    ])

    # Example current week data
    curr = pd.DataFrame([
        {"Category": "Feature Request", "Feedback": "Add export button", "Count": 3, "Customer": ["A", "B", "D"], "Rationale": "Now requested by three customers."},
        {"Category": "Bug Report", "Feedback": "Fix login bug", "Count": 1, "Customer": ["C"], "Rationale": "Still an issue for C."},
        {"Category": "UX Improvement", "Feedback": "Improve dashboard", "Count": 1, "Customer": ["E"], "Rationale": "E wants a better dashboard."}
    ])

    tracker = ChangeTracker()
    changes = tracker.track_changes(curr, prev)
    print("Change Table:")
    print(changes)
    print("\nSummary:")
    print(tracker.summarize_changes(changes))
