import json
import os
from pathlib import Path

import clickhouse_connect
from dotenv import load_dotenv

load_dotenv()

# 1. Load country codes saved by check_world_bank_metadata.py
BASE_DIR = Path(__file__).resolve().parents[2]
COUNTRY_CODES_PATH = BASE_DIR / "data" / "country_codes.json"

with COUNTRY_CODES_PATH.open("r", encoding="utf-8") as file:
    country_codes = json.load(file)
if not country_codes:
    raise ValueError("country_codes.json is empty.")

# 2. Connect to ClickHouse
client = clickhouse_connect.get_client(
    host="localhost",
    port=8123,
    username=os.getenv("CLICKHOUSE_USER", "default"),
    password=os.getenv("CLICKHOUSE_PASSWORD", ""),
)

try:
    # 3. Run language queries
    queries = {
        "Total language records": """
            SELECT count()
            FROM demo_analytics.demo_language_statistics
        """,
        "Top 10 languages in India by speaker count": """
    SELECT
        language,
        speaker_count AS speakers
    FROM demo_analytics.demo_language_statistics
    WHERE upper(trim(area_name)) = 'INDIA'
      AND toUInt32(language_code) % 1000 = 0
    ORDER BY speakers DESC
    LIMIT 10
""",
    }

    for title, sql in queries.items():
        print(f"\n--- {title} ---")
        result = client.query(sql)

        for row in result.result_rows:
            print(row)

    # 4. Query top 10 countries using saved country codes
    # Use query parameters instead of building SQL from raw strings.
    placeholders = ", ".join("{code" + str(i) + ":String}" for i in range(len(country_codes)))

    sql = f"""
        SELECT country_name, population, year
        FROM demo_analytics.demo_country_population
        WHERE country_code IN ({placeholders})
        ORDER BY population DESC
        LIMIT 10
    """

    parameters = {f"code{i}": code for i, code in enumerate(country_codes)}

    print("\n--- Top 10 Countries by Population ---")
    result = client.query(sql, parameters=parameters)

    for row in result.result_rows:
        print(row)

finally:
    client.close()
