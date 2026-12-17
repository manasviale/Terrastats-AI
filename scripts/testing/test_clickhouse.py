import os

import clickhouse_connect
from dotenv import load_dotenv

load_dotenv()


try:
    client = clickhouse_connect.get_client(
        host=os.getenv("CLICKHOUSE_HOST", "localhost"),
        port=int(os.getenv("CLICKHOUSE_PORT", 8123)),
        username=os.getenv("CLICKHOUSE_USER", "default"),
        password=os.getenv("CLICKHOUSE_PASSWORD", ""),
    )

    result = client.query("SELECT version()")
    print("Connected to ClickHouse successfully!")
    print("ClickHouse version:", result.result_rows[0][0])

except Exception as e:
    print("Connection failed:", e)
