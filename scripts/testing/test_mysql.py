import os

import mysql.connector
from dotenv import load_dotenv

load_dotenv()

try:
    conn = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        database=os.getenv("MYSQL_DATABASE"),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        connection_timeout=5,
    )

    if conn.is_connected():
        print("Connected to MySQL successfully!")

        cursor = conn.cursor()
        cursor.execute("""
            SELECT country_code, country_name, population, year
            FROM country_population
            LIMIT 5;
        """)

        for row in cursor.fetchall():
            print(row)

        cursor.close()
        conn.close()

except mysql.connector.Error as error:
    print("MySQL connection or query failed.")
    print("Error:", error)
