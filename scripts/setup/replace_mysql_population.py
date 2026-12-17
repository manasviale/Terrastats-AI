import csv
import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]
CSV_FILE = BASE_DIR / "data" / "world_bank_population_2025.csv"

load_dotenv(BASE_DIR / ".env")


# 1. Read and validate CSV
with CSV_FILE.open("r", encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)
    rows = list(reader)

required_columns = {
    "country_code",
    "country_name",
    "population",
    "year",
}

if not required_columns.issubset(reader.fieldnames or []):
    raise ValueError("CSV is missing required columns.")

if len(rows) != 193:
    raise ValueError(f"Expected 193 countries, found {len(rows)}.")

if any(int(row["year"]) != 2025 for row in rows):
    raise ValueError("CSV contains a year other than 2025.")

codes = [row["country_code"] for row in rows]

if len(codes) != len(set(codes)):
    raise ValueError("Duplicate country codes found.")

for row in rows:
    if not row["country_code"] or not row["country_name"]:
        raise ValueError("Missing country code or country name.")

    if int(row["population"]) <= 0:
        raise ValueError(f"Invalid population: {row}")

if not {"JPN", "USA"}.issubset(set(codes)):
    raise ValueError("Japan or USA is missing from the CSV.")

print("CSV validation successful:", len(rows), "countries")


# 2. Connect to MySQL
conn = mysql.connector.connect(
    host=os.getenv("MYSQL_HOST"),
    port=int(os.getenv("MYSQL_PORT", "3306")),
    database=os.getenv("MYSQL_DATABASE"),
    user=os.getenv("MYSQL_USER"),
    password=os.getenv("MYSQL_PASSWORD"),
)

cursor = conn.cursor()

try:
    conn.start_transaction()

    # 3. Replace existing population records
    cursor.execute("DELETE FROM country_population")

    insert_query = """
        INSERT INTO country_population
        (country_code, country_name, population, year)
        VALUES (%s, %s, %s, %s)
    """

    values = [
        (
            row["country_code"],
            row["country_name"],
            int(row["population"]),
            int(row["year"]),
        )
        for row in rows
    ]

    cursor.executemany(insert_query, values)

    # 4. Verify before committing
    cursor.execute("SELECT COUNT(*) FROM country_population")
    total = cursor.fetchone()[0]

    cursor.execute("""
        SELECT country_code, country_name, population, year
        FROM country_population
        WHERE country_code IN ('JPN', 'USA')
        ORDER BY country_code
    """)

    important_countries = cursor.fetchall()

    if total != 193 or len(important_countries) != 2:
        raise RuntimeError("Database verification failed.")

    conn.commit()

    print("\nMySQL population data updated successfully!")
    print("Total records:", total)
    print("\nJapan and USA:")
    for country in important_countries:
        print(country)

except Exception:
    conn.rollback()
    print("\nUpdate failed. Previous data has been restored.")
    raise

finally:
    cursor.close()
    conn.close()
