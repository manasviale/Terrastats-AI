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
        SELECT area_name, count() AS records
        FROM demo_analytics.demo_language_statistics
        GROUP BY area_name
        ORDER BY records DESC
        LIMIT 30
    """)

    print("Top 30 geographical areas in the dataset:")
    for row in result.result_rows:
        print(row)

finally:
    client.close()
