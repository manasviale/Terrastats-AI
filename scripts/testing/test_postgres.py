import os

import psycopg
from dotenv import load_dotenv

# Load settings from the local .env file
load_dotenv()

try:
    with psycopg.connect(
        host=os.getenv("PGHOST"),
        port=os.getenv("PGPORT"),
        dbname=os.getenv("PGDATABASE"),
        user=os.getenv("PGUSER"),
        password=os.getenv("PGPASSWORD"),
        connect_timeout=5,
    ) as conn:
        with conn.cursor() as cur:
            print("Connected to PostgreSQL successfully!")

            # Read five rows from your table
            cur.execute("""
                SELECT area_name, language, speaker_count, year
                FROM language_statistics
                LIMIT 5;
            """)

            rows = cur.fetchall()

            for row in rows:
                print(row)

except psycopg.Error as error:
    print("PostgreSQL connection or query failed.")
    print("Error:", error)
