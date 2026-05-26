"""
visualize_runner.py
Reads fact_sales.csv from the latest migrate data folder and creates a simple bar chart.
"""

import os
import glob
import pandas as pd
import matplotlib.pyplot as plt

# ── Config ────────────────────────────────────────────────────────────────────
MIGRATE_DATA_DIR = ".claude/skills/migrate/data"
OUTPUT_DIR = ".claude/skills/visualize/output"


def getLatestFolder() -> str:
    folders = sorted(glob.glob(os.path.join(MIGRATE_DATA_DIR, "*")), reverse=True)
    if not folders:
        raise FileNotFoundError("No migrate data found. Run migrate skill first.")
    print(f"Reading from: {folders[0]}")
    return folders[0]


def runVisualize() -> None:
    folder = getLatestFolder()
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Load data
    df = pd.read_csv(os.path.join(folder, "fact_sales.csv"))
    print(f"Loaded fact_sales.csv — {len(df)} rows")

    # Simple bar chart — total sales amount per store
    chart_data = df.groupby("store_sk")["net_amount"].sum().reset_index()

    plt.figure(figsize=(8, 5))
    plt.bar(chart_data["store_sk"].astype(str), chart_data["net_amount"], color="steelblue")
    plt.title("Total Sales by Store")
    plt.xlabel("Store ID")
    plt.ylabel("Total Amount")
    plt.tight_layout()

    output_path = os.path.join(OUTPUT_DIR, "sales_by_store.png")
    plt.savefig(output_path)
    print(f"Chart saved to: {output_path}")


if __name__ == "__main__":
    runVisualize()
