import os

import mysql.connector
import pandas as pd
import psycopg
from dotenv import load_dotenv

load_dotenv()

# 1. Fetch mother-tongue data from PostgreSQL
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

# 3. Display both datasets
print("\n--- Mother-Tongue Data (PostgreSQL) ---")
print(languages.to_string(index=False))

print("\n--- Country Population Data (MySQL) ---")
print(population.to_string(index=False))

print("\nBoth databases were read successfully!")


print("\n--- Dataset Validation ---")

print("Mother-tongue rows:", len(languages))
print("Population rows:", len(population))

print("\nMissing values in mother-tongue data:")
print(languages.isnull().sum())

print("\nMissing values in population data:")
print(population.isnull().sum())

print("\nYears in mother-tongue data:")
print(languages["year"].unique())

print("\nYears in population data:")
print(population["year"].unique())
