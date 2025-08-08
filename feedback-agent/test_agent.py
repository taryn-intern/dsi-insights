
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
from agent import run_weekly_feedback_workflow

if __name__ == "__main__":
    try:
        run_weekly_feedback_workflow()
    except Exception as e:
        print(f"Workflow failed: {e}")
