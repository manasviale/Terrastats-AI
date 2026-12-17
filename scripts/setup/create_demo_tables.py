import os

import clickhouse_connect
from dotenv import load_dotenv

load_dotenv()

client = clickhouse_connect.get_client(
    host=os.getenv("CLICKHOUSE_HOST", "localhost"),
    port=int(os.getenv("CLICKHOUSE_PORT", "8123")),
    username=os.getenv("CLICKHOUSE_USER", "default"),
    password=os.getenv("CLICKHOUSE_PASSWORD", ""),
)

try:
    # Create the demo database
    client.command("CREATE DATABASE IF NOT EXISTS demo_analytics")

    # Table 1: Mother-tongue language statistics
    client.command("""
        CREATE TABLE IF NOT EXISTS demo_analytics.demo_language_statistics
        (
            area_name String,
            language_code String,
            language String,
            speaker_count UInt64,
            year UInt16
        )
        ENGINE = MergeTree()
        ORDER BY (area_name, language)
    """)

    # Table 2: Country population
    client.command("""
        CREATE TABLE IF NOT EXISTS demo_analytics.demo_country_population
        (
            country_code String,
            country_name String,
            population UInt64,
            year UInt16
        )
        ENGINE = MergeTree()
        ORDER BY (country_name, year)
    """)

    print("Demo database and tables created successfully!")

    tables = client.query("SHOW TABLES FROM demo_analytics")
    for table in tables.result_rows:
        print(table[0])
finally:
    client.close()
