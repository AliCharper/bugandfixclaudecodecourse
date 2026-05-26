"""
migrate_runner.py
Reads CSVs from the latest fetchapi data folder and copies them into a
new timestamped folder inside .claude/skills/migrate/data/
"""

import os
import glob
import shutil
import logging
from datetime import datetime

# ── Config ────────────────────────────────────────────────────────────────────
FETCH_DATA_DIR = ".claude/skills/fetchapi/data"
MIGRATE_DATA_DIR = ".claude/skills/migrate/data"
LOG_DIR = ".claude/skills/migrate/logs"

# ── Logging ───────────────────────────────────────────────────────────────────
os.makedirs(LOG_DIR, exist_ok=True)
log_file = os.path.join(LOG_DIR, f"{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.log")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.FileHandler(log_file), logging.StreamHandler()],
)
log = logging.getLogger(__name__)


def getLatestFetchFolder() -> str:
    """Returns the most recently created fetchapi data folder."""
    folders = sorted(glob.glob(os.path.join(FETCH_DATA_DIR, "*")), reverse=True)
    if not folders:
        raise FileNotFoundError(f"No data folders found in {FETCH_DATA_DIR}. Run fetchapi skill first.")
    log.info(f"Source folder: {folders[0]}")
    return folders[0]


def createOutputFolder() -> str:
    """Creates a new timestamped folder inside migrate/data/."""
    folder_name = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    output_path = os.path.join(MIGRATE_DATA_DIR, folder_name)
    os.makedirs(output_path, exist_ok=True)
    log.info(f"Output folder created: {output_path}")
    return output_path


def runMigration() -> None:
    """Main migration runner."""
    log.info("=" * 50)
    log.info("Starting migration")

    source_folder = getLatestFetchFolder()
    output_folder = createOutputFolder()

    csv_files = glob.glob(os.path.join(source_folder, "*.csv"))

    if not csv_files:
        log.warning("No CSV files found in source folder.")
        return

    for csv_path in csv_files:
        filename = os.path.basename(csv_path)
        dest = os.path.join(output_folder, filename)
        try:
            shutil.copy2(csv_path, dest)
            log.info(f"Copied: {filename}")
        except Exception as e:
            log.error(f"Failed to copy {filename}: {e}")

    log.info(f"Migration complete! Files saved to: {output_folder}")
    log.info(f"Log saved to: {log_file}")
    log.info("=" * 50)


if __name__ == "__main__":
    runMigration()
