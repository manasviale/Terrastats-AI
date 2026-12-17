# Database and ETL Documentation

## 1. Why Multiple Databases Are Used
TerraStats AI demonstrates **polyglot data integration**:
- **PostgreSQL** acts as the relational source of truth for **Indian Census 2011 mother-tongue language statistics**.
- **MySQL** acts as the relational source of truth for **World Bank 2025 country population estimates**.
- **ClickHouse** acts as the unified **OLAP analytical warehouse** (`demo_analytics`), storing both datasets in `MergeTree` tables for fast columnar aggregations, rankings, and natural-language query serving.

---

## 2. Database Schemas

### A. PostgreSQL (Source: Language Statistics)
- **Database**: Configured via `PGDATABASE` (default in `.env.example`: `language_data`)
- **Table**: `language_statistics`
- **Columns** (verified in `scripts/setup/load_demo_data.py` & `integrate_databases.py`):
  - `area_name` (String / Text — e.g., `'INDIA'`, `'MAHARASHTRA'`, etc.)
  - `language_code` (String / Text — numeric string code; main scheduled/major languages have `toUInt32(language_code) % 1000 = 0`, while sub-dialects like Bhojpuri have non-zero modulo)
  - `language` (String / Text — e.g., `'HINDI'`, `'BENGALI'`, `'BHOJPURI'`)
  - `speaker_count` (Integer / BigInt)
  - `year` (Integer — `2011`)
- **Data Source**: Census of India 2011 Linguistic Dataset.

### B. MySQL (Source: Country Population)
- **Database**: Configured via `MYSQL_DATABASE` (default in `.env.example`: `tec_project`)
- **Table**: `country_population`
- **Columns** (verified in `scripts/setup/load_demo_data.py` & `integrate_databases.py`):
  - `country_code` (String — ISO3 code, e.g., `'IND'`, `'CHN'`, `'USA'`)
  - `country_name` (String — e.g., `'India'`, `'China'`)
  - `population` (Integer / BigInt)
  - `year` (Integer — `2025`)
- **Data Source**: World Bank 2025 Demographic Dataset (`data/world_bank_population_2025.csv`, loaded/replaced via `scripts/setup/fetch_population_2025.py` and `scripts/setup/replace_mysql_population.py`).

### C. ClickHouse (Analytical Warehouse)
- **Database**: `demo_analytics`
- **Table 1**: `demo_analytics.demo_language_statistics`
  ```sql
  CREATE TABLE IF NOT EXISTS demo_analytics.demo_language_statistics
  (
      area_name String,
      language_code String,
      language String,
      speaker_count UInt64,
      year UInt16
  )
  ENGINE = MergeTree()
  ORDER BY (area_name, language)
  ```
- **Table 2**: `demo_analytics.demo_country_population`
  ```sql
  CREATE TABLE IF NOT EXISTS demo_analytics.demo_country_population
  (
      country_code String,
      country_name String,
      population UInt64,
      year UInt16
  )
  ENGINE = MergeTree()
  ORDER BY (country_name, year)
  ```
- **Querying Notes**:
  - Sovereign country rankings filter `country_code IN (SELECT arrayJoin({codes:Array(String)}))` using `data/country_codes.json` to exclude World Bank regional aggregates (`data/aggregate_codes.json`).
  - Top-level language rankings filter `toUInt32(language_code) % 1000 = 0` so sub-dialects don't double-count with parent languages, whereas specific language lookups (e.g., *"How many people speak Bhojpuri?"*) query `upper(trim(language)) = upper(trim({entity:String}))` directly.

---

## 3. ETL Pipeline & Execution Sequence

1. **Fetch / Update World Bank Population (optional)**:
   - `scripts/setup/fetch_population_2025.py` -> generates/updates `data/world_bank_population_2025.csv`.
   - `scripts/setup/replace_mysql_population.py` -> updates MySQL `country_population`.
2. **Validate Source Databases**:
   - `scripts/setup/integrate_databases.py` -> connects to PostgreSQL and MySQL, reads both tables into `pandas` DataFrames, prints row counts, checks `.isnull().sum()`, and prints unique `year` values.
3. **Create ClickHouse Tables**:
   - `scripts/setup/create_demo_tables.py` -> creates `demo_analytics` database and both `MergeTree` tables.
4. **Load Data into ClickHouse (Idempotent)**:
   - `scripts/setup/load_demo_data.py`:
     - Extracts `language_statistics` from PostgreSQL via `psycopg` + `pandas.read_sql_query`.
     - Extracts `country_population` from MySQL via `mysql.connector` + `pandas.read_sql_query`.
     - Runs `TRUNCATE TABLE IF EXISTS` on both ClickHouse tables to prevent duplicates.
     - Inserts both DataFrames via `client.insert_df(...)` and verifies row counts with `SELECT count()`.
