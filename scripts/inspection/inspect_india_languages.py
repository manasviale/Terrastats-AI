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
    result = client.query("""
        SELECT
            area_name,
            language_code,
            language,
            speaker_count,
            year
        FROM demo_analytics.demo_language_statistics
        WHERE upper(trim(area_name)) = 'INDIA'
        ORDER BY speaker_count DESC
        LIMIT 15
    """)

    print("Largest India-level language records:")
    for row in result.result_rows:
        print(row)

finally:
    client.close()
