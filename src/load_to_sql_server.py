"""Load the cleaned dataset into SQL Server as the ``Fact_Sales`` table.

Usage
-----
    python src/load_to_sql_server.py                 # Windows authentication
    python src/load_to_sql_server.py --sql-auth      # SQL authentication

Connection settings come from environment variables (see ``.env.example``);
credentials are never stored in the repository.
"""
from __future__ import annotations

import argparse
import os
import urllib.parse
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parents[1]
CLEAN_CSV = ROOT / "data" / "processed" / "electronic_sales_clean.csv"


def build_engine(sql_auth: bool):
    server = os.getenv("SQL_SERVER", r"localhost\SQLEXPRESS")
    database = os.getenv("SQL_DATABASE", "Customer_Analysis")
    driver = os.getenv("SQL_DRIVER", "ODBC Driver 17 for SQL Server")

    conn = f"DRIVER={{{driver}}};SERVER={server};DATABASE={database};TrustServerCertificate=yes;"
    if sql_auth:
        conn += f"UID={os.environ['SQL_USER']};PWD={os.environ['SQL_PASSWORD']};"
    else:
        conn += "Trusted_Connection=yes;"

    params = urllib.parse.quote_plus(conn)
    return create_engine(f"mssql+pyodbc:///?odbc_connect={params}", fast_executemany=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sql-auth", action="store_true", help="use SQL_USER / SQL_PASSWORD")
    parser.add_argument("--table", default="Fact_Sales")
    args = parser.parse_args()

    df = pd.read_csv(CLEAN_CSV, parse_dates=["purchase_date"])
    engine = build_engine(args.sql_auth)

    df.to_sql(args.table, engine, if_exists="replace", index=False, chunksize=2000)
    n = pd.read_sql(f"SELECT COUNT(*) AS n FROM {args.table}", engine)["n"].iloc[0]
    print(f"Loaded {len(df):,} rows -> {args.table} (table now has {n:,} rows)")


if __name__ == "__main__":
    main()
