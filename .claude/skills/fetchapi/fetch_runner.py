"""Fetch CSV files concurrently with async httpx, save to timestamped data dir, and log results."""
from __future__ import annotations

import asyncio
import logging
from datetime import datetime
from pathlib import Path

import httpx

URLS: list[str] = [
    "https://raw.githubusercontent.com/anshlambagit/AnshLambaYoutube/refs/heads/main/DBT_Masterclass/dim_customer.csv",
    "https://raw.githubusercontent.com/anshlambagit/AnshLambaYoutube/refs/heads/main/DBT_Masterclass/dim_store.csv",
    "https://raw.githubusercontent.com/anshlambagit/AnshLambaYoutube/refs/heads/main/DBT_Masterclass/dim_date.csv",
    "https://raw.githubusercontent.com/anshlambagit/AnshLambaYoutube/refs/heads/main/DBT_Masterclass/dim_product.csv",
    "https://raw.githubusercontent.com/anshlambagit/AnshLambaYoutube/refs/heads/main/DBT_Masterclass/fact_sales.csv",
    "https://raw.githubusercontent.com/anshlambagit/AnshLambaYoutube/refs/heads/main/DBT_Masterclass/fact_returns.csv",
]

SKILL_DIR = Path(__file__).resolve().parent
DATA_ROOT = SKILL_DIR / "data"
LOGS_ROOT = SKILL_DIR / "logs"


def buildLogger(logFile: Path) -> logging.Logger:
    """Create a file+stream logger writing to logFile."""
    logger = logging.getLogger("fetchAPI")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    fh = logging.FileHandler(logFile, encoding="utf-8")
    fh.setFormatter(fmt)
    sh = logging.StreamHandler()
    sh.setFormatter(fmt)
    logger.addHandler(fh)
    logger.addHandler(sh)
    return logger


async def fetchOne(
    client: httpx.AsyncClient,
    url: str,
    targetDir: Path,
    logger: logging.Logger,
) -> tuple[str, bool, str]:
    """Fetch a single URL and write it to targetDir. Returns (url, success, message)."""
    fileName = url.rsplit("/", 1)[-1]
    outPath = targetDir / fileName
    logger.info("Requesting %s", url)
    try:
        resp = await client.get(url, timeout=30.0)
        resp.raise_for_status()
        outPath.write_bytes(resp.content)
        logger.info(
            "SUCCESS %s -> %s (%d bytes, status %d)",
            url, outPath.name, len(resp.content), resp.status_code,
        )
        return url, True, f"saved {outPath.name}"
    except httpx.HTTPStatusError as e:
        logger.error("HTTP %d for %s: %s", e.response.status_code, url, e)
        return url, False, f"HTTP {e.response.status_code}"
    except Exception as e:  # noqa: BLE001 — log and report all failures
        logger.error("FAILED %s: %s", url, e)
        return url, False, str(e)


async def runAll() -> None:
    """Drive the full fetch + persistence + logging flow."""
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    dataDir = DATA_ROOT / timestamp
    logDir = LOGS_ROOT / timestamp
    dataDir.mkdir(parents=True, exist_ok=True)
    logDir.mkdir(parents=True, exist_ok=True)

    logger = buildLogger(logDir / "fetchAPI.log")
    logger.info("Run started at %s", timestamp)
    logger.info("Data dir: %s", dataDir)
    logger.info("Log dir:  %s", logDir)
    logger.info("Total URLs: %d", len(URLS))

    async with httpx.AsyncClient(follow_redirects=True) as client:
        results = await asyncio.gather(
            *(fetchOne(client, u, dataDir, logger) for u in URLS)
        )

    successes = [r for r in results if r[1]]
    failures = [r for r in results if not r[1]]
    logger.info("Summary: %d succeeded, %d failed", len(successes), len(failures))
    for url, _, msg in successes:
        logger.info("  OK   %s -> %s", url, msg)
    for url, _, msg in failures:
        logger.info("  FAIL %s -> %s", url, msg)
    logger.info("Run finished.")


if __name__ == "__main__":
    asyncio.run(runAll())
