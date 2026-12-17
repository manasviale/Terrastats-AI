import json
from pathlib import Path

import pandas as pd
import requests

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"

COUNTRY_CODES_FILE = DATA_DIR / "country_codes.json"
OUTPUT_FILE = DATA_DIR / "world_bank_population_2025.csv"

# Load your existing sovereign-country codes
with COUNTRY_CODES_FILE.open("r", encoding="utf-8") as file:
    country_codes = set(json.load(file))

# World Bank population indicator
url = "https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL"

params = {
    "format": "json",
    "date": "2025",
    "per_page": 1000,
}

print("Fetching 2025 population data from World Bank...")

response = requests.get(url, params=params, timeout=60)
response.raise_for_status()

result = response.json()

if not isinstance(result, list) or len(result) < 2:
    raise RuntimeError(f"Unexpected API response: {result}")

metadata = result[0]
api_records = result[1] or []

# Handle pagination
for page in range(2, metadata["pages"] + 1):
    params["page"] = page

    response = requests.get(url, params=params, timeout=60)
    response.raise_for_status()

    page_result = response.json()
    api_records.extend(page_result[1] or [])

# Keep only your selected sovereign countries
rows = []

for item in api_records:
    code = item.get("countryiso3code")
    population = item.get("value")

    if code in country_codes and population is not None:
        rows.append(
            {
                "country_code": code,
                "country_name": item["country"]["value"],
                "population": int(population),
                "year": 2025,
            }
        )

df = pd.DataFrame(
    rows,
    columns=[
        "country_code",
        "country_name",
        "population",
        "year",
    ],
)

df = df.drop_duplicates(subset=["country_code"])

DATA_DIR.mkdir(exist_ok=True)
df.to_csv(OUTPUT_FILE, index=False)

print("\n--- Download Results ---")
print("API records:", len(api_records))
print("Sovereign countries in your code list:", len(country_codes))
print("Countries with 2025 population data:", len(df))
print("Missing population records:", len(country_codes) - len(df))

print("\nJapan:")
print(df[df["country_code"] == "JPN"].to_string(index=False))

print("\nUSA:")
print(df[df["country_code"] == "USA"].to_string(index=False))

print("\nIndia:")
print(df[df["country_code"] == "IND"].to_string(index=False))

print("\nChina:")
print(df[df["country_code"] == "CHN"].to_string(index=False))

print("\nSaved dataset:", OUTPUT_FILE)
