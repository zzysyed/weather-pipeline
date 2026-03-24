# src/scheduler.py
# Responsibility: Automate the ETL pipeline on a set interval

import sys
import os
import time
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.etl_pipeline import run_pipeline
from src.reporter import print_report
from config.config import FETCH_INTERVAL_MINUTES


def run_scheduler():
    """Runs the pipeline repeatedly on a fixed interval."""
    print("⏰ Scheduler started.")
    print(f"🔁 Pipeline will run every {FETCH_INTERVAL_MINUTES} minute(s).")
    print("Press Ctrl+C to stop.\n")

    while True:
        try:
            print(f"🕐 Run started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            run_pipeline()
            print_report()
            print(f"⏳ Next run in {FETCH_INTERVAL_MINUTES} minute(s)...\n")
            time.sleep(FETCH_INTERVAL_MINUTES * 60)

        except KeyboardInterrupt:
            print("\n🛑 Scheduler stopped by user.")
            break
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            print("⏳ Retrying in 1 minute...")
            time.sleep(60)


if __name__ == "__main__":
    run_scheduler()