import os

import clickhouse_connect
from dotenv import load_dotenv

load_dotenv()

client = clickhouse_connect.get_client(
    host="localhost",
    port=8123,
    username=os.getenv("CLICKHOUSE_USER", "default"),
    password=os.getenv("CLICKHOUSE_PASSWORD", ""),
)

try:
    # Check how many national records match our filter
    result = client.query("""
        SELECT count()
        FROM demo_analytics.demo_language_statistics
        WHERE upper(trim(area_name)) = 'INDIA'
          AND toUInt32(language_code) % 1000 = 0
    """)

    print("Main-category records for India:", result.result_rows[0][0])

    # Inspect the selected records
    result = client.query("""
        SELECT
            language_code,
            language,
            speaker_count
        FROM demo_analytics.demo_language_statistics
        WHERE upper(trim(area_name)) = 'INDIA'
          AND toUInt32(language_code) % 1000 = 0
        ORDER BY speaker_count DESC
        LIMIT 20
    """)

    print("\nTop 20 selected language records:")
    for row in result.result_rows:
        print(row)

finally:
    client.close()
