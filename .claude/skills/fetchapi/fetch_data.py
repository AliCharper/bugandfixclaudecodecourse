import asyncio
import httpx
import logging
import os
from pathlib import Path
from datetime import datetime

# Configuration
URLS = [
    "https://raw.githubusercontent.com/anshlambagit/AnshLambaYoutube/refs/heads/main/DBT_Masterclass/dim_customer.csv",
    "https://raw.githubusercontent.com/anshlambagit/AnshLambaYoutube/refs/heads/main/DBT_Masterclass/dim_store.csv",
    "https://raw.githubusercontent.com/anshlambagit/AnshLambaYoutube/refs/heads/main/DBT_Masterclass/dim_date.csv",
    "https://raw.githubusercontent.com/anshlambagit/AnshLambaYoutube/refs/heads/main/DBT_Masterclass/dim_product.csv",
    "https://raw.githubusercontent.com/anshlambagit/AnshLambaYoutube/refs/heads/main/DBT_Masterclass/fact_sales.csv",
    "https://raw.githubusercontent.com/anshlambagit/AnshLambaYoutube/refs/heads/main/DBT_Masterclass/fact_returns.csv",
]

BASE_DIR = Path(__file__).parent


def setup_directories():
    """Create necessary directories with timestamp."""
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    data_dir = BASE_DIR / "data" / timestamp
    log_dir = BASE_DIR / "logs" / timestamp

    data_dir.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)

    return timestamp, data_dir, log_dir


def setup_logging(log_dir):
    """Configure logging to file and console."""
    log_file = log_dir / "fetchAPI.log"

    logger = logging.getLogger(__name__)
    logger.setLevel(logging.DEBUG)

    # File handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.DEBUG)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

    # Formatter
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


async def fetch_and_save_csv(client, url, data_dir, logger):
    """Fetch a single CSV file and save it."""
    filename = url.split("/")[-1]
    filepath = data_dir / filename

    try:
        logger.info(f"Fetching: {url}")
        response = await client.get(url, timeout=30)
        response.raise_for_status()

        # Save to file
        with open(filepath, 'wb') as f:
            f.write(response.content)

        logger.info(f"Successfully saved: {filename} ({len(response.content)} bytes)")
        return True, filename, None
    except httpx.HTTPError as e:
        error_msg = f"HTTP Error fetching {filename}: {str(e)}"
        logger.error(error_msg)
        return False, filename, str(e)
    except Exception as e:
        error_msg = f"Error fetching {filename}: {str(e)}"
        logger.error(error_msg)
        return False, filename, str(e)


async def fetch_all_csvs(data_dir, logger):
    """Fetch all CSV files concurrently."""
    logger.info("=" * 80)
    logger.info("Starting CSV fetch operation")
    logger.info("=" * 80)
    logger.info(f"Destination directory: {data_dir}")
    logger.info(f"URLs to fetch: {len(URLS)}")

    async with httpx.AsyncClient() as client:
        tasks = [fetch_and_save_csv(client, url, data_dir, logger) for url in URLS]
        results = await asyncio.gather(*tasks)

    # Log summary
    successful = sum(1 for success, _, _ in results if success)
    failed = sum(1 for success, _, _ in results if not success)

    logger.info("=" * 80)
    logger.info(f"Fetch operation completed: {successful} successful, {failed} failed")
    logger.info("=" * 80)

    if failed > 0:
        logger.warning("Failed downloads:")
        for success, filename, error in results:
            if not success:
                logger.warning(f"  - {filename}: {error}")

    return results


def main():
    """Main execution function."""
    timestamp, data_dir, log_dir = setup_directories()
    logger = setup_logging(log_dir)

    print(f"\nFetching CSV files...")
    print(f"Timestamp: {timestamp}")
    print(f"Data directory: {data_dir}")
    print(f"Log directory: {log_dir}\n")

    # Run async fetch
    results = asyncio.run(fetch_all_csvs(data_dir, logger))

    # Print summary
    successful = sum(1 for success, _, _ in results if success)
    failed = sum(1 for success, _, _ in results if not success)

    print(f"\nResults: {successful} successful, {failed} failed")
    print(f"Log file: {log_dir / 'fetchAPI.log'}")
    print(f"Data saved to: {data_dir}\n")

    return timestamp, data_dir, log_dir


if __name__ == "__main__":
    timestamp, data_dir, log_dir = main()
