# TerraStats AI — Complete Project Handover Document

This single-file handover document consolidates the complete architecture, database schemas, ETL pipeline, API reference, frontend/backend implementation, setup guide, testing status, and instructions for **Claude**.

---

## 1. Project Overview
**TerraStats AI** unifies Indian Census 2011 mother-tongue language statistics (PostgreSQL) and World Bank 2025 country population estimates (MySQL) into a **ClickHouse** analytical warehouse (`demo_analytics`), served via **FastAPI** and a **22-language vanilla HTML/Tailwind/Chart.js** dashboard with **Ollama (`llama3.2`)** natural-language querying.

---

## 2. Complete Technology Stack
- **Frontend**: Vanilla HTML5, Tailwind CSS (CDN), Chart.js (CDN), Lucide Icons (CDN), `i18next` `23.16.8` (CDN + fallback), Vanilla JS (`static/app.js`, `static/i18n/i18n.js`, `static/cursor.js`). *No React or npm.*
- **Backend**: Python 3.14, FastAPI `0.162.0`, Uvicorn `0.54.0`, Pydantic `2.14.1`, `python-dotenv` `1.2.4`.
- **AI / LLM**: Ollama (`http://localhost:11434/api/generate`), `llama3.2`.
- **Databases**: ClickHouse (`clickhouse-connect==1.11.0`, WSL2), PostgreSQL (`psycopg==3.3.6`), MySQL (`mysql-connector-python==26.10.0`).
- **ETL & Testing**: `pandas==3.1.0`, `numpy==2.5.4`, `requests==2.34.2`, `pytest`, `httpx`.

---

## 3. System Architecture
```mermaid
flowchart TB
    User["User Browser (22 Languages + RTL + Custom Cursor)"]
    Frontend["Frontend (static/index.html, app.js, i18n.js, cursor.js)"]
    Backend["FastAPI (api.py, routes/*, services/query_service.py)"]
    Ollama["Ollama (localhost:11434 - llama3.2)"]
    CH["ClickHouse in WSL2 (demo_analytics)"]
    PG["PostgreSQL (language_statistics)"]
    MYSQL["MySQL (country_population)"]
    ETL["scripts/setup/load_demo_data.py"]

    User <--> Frontend
    Frontend <--> Backend
    Backend <--> Ollama
    Backend <--> CH
    PG --> ETL
    MYSQL --> ETL
    ETL --> CH
```

---

## 4. Database Schemas & ETL
- **PostgreSQL** (`language_data.language_statistics`): `area_name`, `language_code`, `language`, `speaker_count`, `year`.
- **MySQL** (`tec_project.country_population`): `country_code`, `country_name`, `population`, `year`.
- **ClickHouse** (`demo_analytics`):
  - `demo_language_statistics(area_name String, language_code String, language String, speaker_count UInt64, year UInt16)` (`MergeTree`, `ORDER BY (area_name, language)`)
  - `demo_country_population(country_code String, country_name String, population UInt64, year UInt16)` (`MergeTree`, `ORDER BY (country_name, year)`)
- **ETL**: `scripts/setup/create_demo_tables.py` creates tables; `scripts/setup/load_demo_data.py` truncates ClickHouse tables and loads DataFrames from PostgreSQL and MySQL.

---

## 5. API Reference
- `GET /` -> `{"message": "Demo Data Integration API is running"}`
- `GET /dashboard` -> Serves `static/index.html` (`Cache-Control: no-store`).
- `GET /health` -> Executes `SELECT 1` on ClickHouse (`200` or `503`).
- `GET /languages/top?limit=10` -> Top Indian languages (`1..50`).
- `GET /population/top?limit=10` -> Top sovereign countries (`1..50`, filtered by `data/country_codes.json`).
- `POST /ask` -> Body `{"question": "...", "language": "en"}`. Extracts `QueryIntent` via Ollama, runs parameterized ClickHouse SQL, returns `{question, category, entity/area, year, count, data}` or `{needs_clarification: true, message}`.

---

## 6. Frontend & i18n
- **22 Languages**: `en`, `as`, `bn`, `brx`, `doi`, `gom`, `gu`, `hi`, `kn`, `ks` (RTL), `mai`, `ml`, `mni`, `mr`, `ne`, `or`, `pa`, `sa`, `sat`, `sd` (RTL), `ta`, `te`.
- **Entity Localization**: `TerraStatsI18n.localizeEntity()` translates language, area, and country names in charts, tables, KPIs, and hero cards.
- **Custom Cursor**: `static/cursor.js` (`requestAnimationFrame` dot + trailing ring, disabled on touch & `prefers-reduced-motion`).

---

## 7. Setup & Execution (Windows)
1. `python -m venv .venv` & `.\.venv\Scripts\Activate.ps1` & `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and set DB/Ollama variables.
3. Start ClickHouse in WSL2 (`wsl -u root service clickhouse-server start`), run `create_demo_tables.py` and `load_demo_data.py`.
4. Run `.\start_demo.ps1` (or `uvicorn api:app --host 127.0.0.1 --port 8000 --reload`) and open `http://127.0.0.1:8000/dashboard`.

---

## 8. INSTRUCTIONS FOR THE NEXT AI ASSISTANT — CLAUDE
1. Understand the existing architecture before suggesting changes.
2. Inspect relevant source files before modifying anything.
3. Preserve all existing functionality (22-language i18n, RTL for `ks`/`sd`, custom cursor, parameterized ClickHouse SQL).
4. Avoid unnecessary redesigns or technology changes (keep vanilla HTML/JS, do not rewrite to React).
5. Never assume that a feature is implemented without checking the code.
6. Provide exact file paths and precise code changes when helping with development.
7. Avoid exposing credentials or secrets.
