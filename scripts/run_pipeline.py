"""
Master Pipeline Runner
Project: Bluestock Fintech Mutual Fund Analytics Capstone

Executes the end-to-end data pipeline sequentially:
1. Data Ingestion
2. Data Cleaning
3. SQLite Database Load
4. Fund Performance Metrics (Day 4)
5. Advanced Analytics & Risk Metrics (Day 6)
6. Fund Recommender (Day 6)

Usage:
    python scripts/run_pipeline.py
"""

from pathlib import Path
import subprocess
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = BASE_DIR / "scripts"

PIPELINE_STEPS = [
    ("Data Ingestion", "data_ingestion.py"),
    ("Data Cleaning", "data_cleaning.py"),
    ("Load SQLite Database", "load_database.py"),
    ("Performance Metrics", "compute_metrics.py"),
    ("Advanced Analytics", "advanced_analytics.py"),
    ("Fund Recommender", "recommender.py"),
]


def run_step(label: str, script_name: str) -> None:
    """Run a single pipeline script using the active Python interpreter."""
    script_path = SCRIPTS_DIR / script_name
    if not script_path.exists():
        print(f"[SKIP] {label}: {script_name} not found.")
        return

    print(f"\n{'=' * 60}")
    print(f"[RUNNING] {label} ({script_name})")
    print(f"{'=' * 60}")
    result = subprocess.run([sys.executable, str(script_path)], check=False)
    if result.returncode != 0:
        raise RuntimeError(f"Step '{label}' ({script_name}) failed with exit code {result.returncode}.")
    print(f"[DONE] {label}")


def main() -> None:
    print("Starting Bluestock Mutual Fund Analytics Pipeline...")
    for label, script_name in PIPELINE_STEPS:
        run_step(label, script_name)
    print("\nPipeline completed successfully.")


if __name__ == "__main__":
    main()