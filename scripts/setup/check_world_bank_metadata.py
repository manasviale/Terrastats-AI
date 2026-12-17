import json
from pathlib import Path

import requests

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

url = "https://api.worldbank.org/v2/country"

params = {"format": "json", "per_page": 400}

response = requests.get(url, params=params, timeout=30)
response.raise_for_status()

entries = response.json()[1]

# Individual World Bank economies
economies = {
    item["id"]
    for item in entries
    if item.get("region", {}).get("id") and item.get("capitalCity", "").strip()
}

# World Bank aggregate and other entries
aggregates = {item["id"] for item in entries if item["id"] not in economies}

# Territories and dependencies present in this dataset.
# These are excluded from the sovereign-country ranking.
territory_codes = {
    "ABW",  # Aruba
    "ASM",  # American Samoa
    "BMU",  # Bermuda
    "CUW",  # Curacao
    "CYM",  # Cayman Islands
    "FRO",  # Faroe Islands
    "GRL",  # Greenland
    "GUM",  # Guam
    "IMN",  # Isle of Man
    "MAF",  # Saint Martin
    "MNP",  # Northern Mariana Islands
    "NCL",  # New Caledonia
    "PRI",  # Puerto Rico
    "PYF",  # French Polynesia
    "SXM",  # Sint Maarten
    "TCA",  # Turks and Caicos Islands
    "VGB",  # British Virgin Islands
    "VIR",  # US Virgin Islands
}

# Sovereign-country codes for population rankings
sovereign_countries = economies - territory_codes

# Save all three datasets
files = {
    "country_codes.json": sovereign_countries,
    "economy_codes.json": economies,
    "aggregate_codes.json": aggregates,
}

for filename, codes in files.items():
    path = DATA_DIR / filename

    with path.open("w", encoding="utf-8") as file:
        json.dump(sorted(codes), file, indent=2)

    print(f"{filename}: {len(codes)} entries saved")

print("\nClassification checks:")
print("India included:", "IND" in sovereign_countries)
print("Dominica included:", "DMA" in sovereign_countries)
print("American Samoa excluded:", "ASM" not in sovereign_countries)
print("Greenland excluded:", "GRL" not in sovereign_countries)
print("Faroe Islands excluded:", "FRO" not in sovereign_countries)

print("\nMetadata files generated successfully!")
