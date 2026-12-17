# Claude Project Context — TerraStats AI

## INSTRUCTIONS FOR THE NEXT AI ASSISTANT — CLAUDE

### Project Summary
**TerraStats AI** is a full-stack demographic and linguistic analytics dashboard built on **FastAPI** (Python 3.14), **ClickHouse** (running in WSL2), **PostgreSQL**, **MySQL**, **Ollama (`llama3.2`)**, and a **vanilla HTML5 + Tailwind CSS + Chart.js + JavaScript** frontend (`static/`).

### Exact Technology Stack
- **Frontend**: Vanilla HTML5, Tailwind CSS (CDN), Chart.js (CDN), Lucide Icons (CDN), `i18next` `23.16.8` (CDN + offline fallback), Vanilla JS (`static/app.js`, `static/i18n/i18n.js`, `static/cursor.js`). **There is NO React, NO `package.json`, and NO `node_modules`.**
- **Backend**: FastAPI `0.162.0`, Uvicorn `0.54.0`, Pydantic `2.14.1`, `python-dotenv` `1.2.4`.
- **AI / LLM**: Ollama (`http://localhost:11434/api/generate`), `llama3.2`.
- **Databases**: ClickHouse (`clickhouse-connect==1.11.0`), PostgreSQL (`psycopg==3.3.6`), MySQL (`mysql-connector-python==26.10.0`).

### Important File Paths
- `api.py`: FastAPI app entrypoint, CORS, static mount.
- `app/database/clickhouse.py`: `get_clickhouse_client()`.
- `app/routes/dashboard.py`: `GET /`, `GET /dashboard` (serves `static/index.html` with `Cache-Control: no-store`).
- `app/routes/analytics.py`: `GET /health`, `GET /languages/top`, `GET /population/top`.
- `app/routes/query.py`: `POST /ask` (`QuestionRequest(question, language="en")`).
- `app/services/query_service.py`: `QueryIntent`, `understand_question()`, `translate_text()`.
- `static/index.html`, `static/app.js`, `static/cursor.js`, `static/i18n/i18n.js`, `static/i18n/locales/*.json` (22 languages).
- `scripts/setup/create_demo_tables.py`, `scripts/setup/load_demo_data.py`.

### Database Schemas
- **PostgreSQL** (`language_data.language_statistics`): `area_name`, `language_code`, `language`, `speaker_count`, `year`.
- **MySQL** (`tec_project.country_population`): `country_code`, `country_name`, `population`, `year`.
- **ClickHouse** (`demo_analytics`):
  - `demo_language_statistics(area_name String, language_code String, language String, speaker_count UInt64, year UInt16)` (`MergeTree`, `ORDER BY (area_name, language)`)
  - `demo_country_population(country_code String, country_name String, population UInt64, year UInt16)` (`MergeTree`, `ORDER BY (country_name, year)`)

### Mandatory Rules for Future Development
1. **Understand the existing architecture before suggesting changes.**
2. **Inspect relevant source files before modifying anything.**
3. **Preserve all existing functionality** (including the 22-language i18n system, RTL support for `ks`/`sd`, custom cursor, and parameterized ClickHouse queries).
4. **Avoid unnecessary redesigns or technology changes** (do not rewrite the vanilla frontend into React).
5. **Never assume that a feature is implemented without checking the code.**
6. **Provide exact file paths and precise code changes when helping with development.**
7. **Avoid exposing credentials or secrets** (never print `.env` values).
