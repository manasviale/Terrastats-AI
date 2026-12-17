import os
import sys

import clickhouse_connect
import mysql.connector
import pandas as pd
import psycopg
from dotenv import load_dotenv


def validate_languages(df: pd.DataFrame) -> None:
    if df.empty:
        raise ValueError("Language dataset is empty.")
    required_cols = ["area_name", "language_code", "language", "speaker_count", "year"]
    if df[required_cols].isnull().any().any():
        raise ValueError("Language dataset contains null values in required columns.")
    codes = df["language_code"].astype(str).str.strip()
    if not codes.str.isdigit().all():
        raise ValueError("Language dataset contains non-numeric language_code values.")
    if not df["year"].between(1900, 2100).all():
        raise ValueError("Language dataset contains out-of-range year values.")


def validate_population(df: pd.DataFrame) -> None:
    if df.empty:
        raise ValueError("Population dataset is empty.")
    required_cols = ["country_code", "country_name", "population", "year"]
    if df[required_cols].isnull().any().any():
        raise ValueError("Population dataset contains null values in required columns.")
    if not df["year"].between(1900, 2100).all():
        raise ValueError("Population dataset contains out-of-range year values.")


def main() -> None:
    load_dotenv()

    # 1. Fetch language data from PostgreSQL
    with psycopg.connect(
        host=os.getenv("PGHOST"),
        port=os.getenv("PGPORT"),
        dbname=os.getenv("PGDATABASE"),
        user=os.getenv("PGUSER"),
        password=os.getenv("PGPASSWORD"),
    ) as pg_conn:
        languages = pd.read_sql_query(
            """
            SELECT area_name, language_code, language,
                   speaker_count, year
            FROM language_statistics;
            """,
            pg_conn,
        )

    # 2. Fetch population data from MySQL
    mysql_conn = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        database=os.getenv("MYSQL_DATABASE"),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
    )

    try:
        population = pd.read_sql_query(
            """
            SELECT country_code, country_name, population, year
            FROM country_population;
            """,
            mysql_conn,
        )
    finally:
        mysql_conn.close()

    # 3. Validate extracted datasets before touching ClickHouse
    validate_languages(languages)
    validate_population(population)

    # 4. Connect to ClickHouse and load into staging tables
    client = clickhouse_connect.get_client(
        host=os.getenv("CLICKHOUSE_HOST", "localhost"),
        port=int(os.getenv("CLICKHOUSE_PORT", "8123")),
        username=os.getenv("CLICKHOUSE_USER", "default"),
        password=os.getenv("CLICKHOUSE_PASSWORD", ""),
    )

    lang_live = "demo_analytics.demo_language_statistics"
    lang_staging = "demo_analytics.demo_language_statistics_staging"
    pop_live = "demo_analytics.demo_country_population"
    pop_staging = "demo_analytics.demo_country_population_staging"

    try:
        client.command(f"DROP TABLE IF EXISTS {lang_staging}")
        client.command(f"DROP TABLE IF EXISTS {pop_staging}")

        client.command(f"CREATE TABLE {lang_staging} AS {lang_live}")
        client.command(f"CREATE TABLE {pop_staging} AS {pop_live}")

        client.insert_df(lang_staging, languages)
        client.insert_df(pop_staging, population)

        lang_staging_count = client.query(f"SELECT count() FROM {lang_staging}").result_rows[0][0]
        pop_staging_count = client.query(f"SELECT count() FROM {pop_staging}").result_rows[0][0]

        if lang_staging_count <= 0 or pop_staging_count <= 0:
            raise RuntimeError("Staging table row count verification failed.")

        # 5. Atomically swap staging and live tables, then drop staging
        client.command(f"EXCHANGE TABLES {lang_live} AND {lang_staging}")
        client.command(f"EXCHANGE TABLES {pop_live} AND {pop_staging}")

        client.command(f"DROP TABLE IF EXISTS {lang_staging}")
        client.command(f"DROP TABLE IF EXISTS {pop_staging}")

        print(f"Loaded {lang_staging_count} language records.")
        print(f"Loaded {pop_staging_count} population records.")
    finally:
        client.close()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ETL failed: {exc}", file=sys.stderr)
        sys.exit(1)
