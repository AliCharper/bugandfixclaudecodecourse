import os
import glob
import pandas as pd

MIGRATE_DATA_DIR = ".claude/skills/migrate/data"

# Get latest folder
folders = sorted(glob.glob(os.path.join(MIGRATE_DATA_DIR, "*")), reverse=True)
folder = folders[0]
print(f"Reading from: {folder}\n")

# Read all CSVs
for file in glob.glob(os.path.join(folder, "*.csv")):
    df = pd.read_csv(file)
    print(f"--- {os.path.basename(file)} ---")
    print(df)
    print()