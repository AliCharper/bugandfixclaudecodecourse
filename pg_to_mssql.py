"""Copy data from a PostgreSQL database to a SQL Server database.

Requirements:
    pip install pandas sqlalchemy psycopg2-binary pyodbc
    SQL Server ODBC Driver 17 or 18 installed on the host.

Usage:
    Set the connection strings + TABLES below, then:
        python pg_to_mssql.py
"""

from __future__ import annotations

import urllib.parse

import pandas as pd
from sqlalchemy import create_engine


# --- Configure connections ------------------------------------------------

PG_URL = "postgresql+psycopg2://pg_user:pg_password@localhost:5432/source_db"

MSSQL_ODBC = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=target_db;"
    "UID=sa;"
    "PWD=YourStrong!Passw0rd;"
    "TrustServerCertificate=yes;"
)
MSSQL_URL = f"mssql+pyodbc:///?odbc_connect={urllib.parse.quote_plus(MSSQL_ODBC)}"


# Tables to copy: (source_table, destination_table)
TABLES = [
    ("public.customers", "customers"),
    ("public.orders", "orders"),
]

CHUNK_SIZE = 10_000


def copy_table(pg_engine, mssql_engine, source: str, destination: str) -> int:
    rows = 0
    reader = pd.read_sql_table(
        source.split(".")[-1],
        pg_engine,
        schema=source.split(".")[0] if "." in source else None,
        chunksize=CHUNK_SIZE,
    )
    first = True
    for chunk in reader:
        chunk.to_sql(
            destination,
            mssql_engine,
            if_exists="replace" if first else "append",
            index=False,
            chunksize=1_000,
            method=None,
        )
        rows += len(chunk)
        first = False
        print(f"  {source} -> {destination}: {rows:,} rows")
    return rows


def main() -> None:
    pg_engine = create_engine(PG_URL)
    mssql_engine = create_engine(MSSQL_URL, fast_executemany=True)

    try:
        for source, destination in TABLES:
            print(f"Copying {source} -> {destination} ...")
            total = copy_table(pg_engine, mssql_engine, source, destination)
            print(f"Done: {total:,} rows.\n")
    finally:
        pg_engine.dispose()
        mssql_engine.dispose()


if __name__ == "__main__":
    main()
