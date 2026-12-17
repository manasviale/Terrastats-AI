# TerraStats AI — Complete Technical Documentation

## 1. Technology Stack & Verified Versions

### Implemented Technologies
| Layer | Technology | Verified Version / Source | Purpose |
| :--- | :--- | :--- | :--- |
| **Backend Framework** | FastAPI | `0.162.0` (`requirements.txt`) | REST API, static file serving, OpenAPI docs |
| **ASGI Server** | Uvicorn | `0.54.0` (`requirements.txt`) | Serves FastAPI app (`api:app`) |
| **Validation / Schemas** | Pydantic | `2.14.1` (`requirements.txt`) | `QueryIntent` & `QuestionRequest` validation |
| **Analytical Database** | ClickHouse | `clickhouse-connect==1.11.0` | Columnar OLAP store (`demo_analytics`) |
| **Source DB (Languages)** | PostgreSQL | `psycopg==3.3.6` | Stores `language_statistics` |
| **Source DB (Population)** | MySQL | `mysql-connector-python==26.10.0` | Stores `country_population` |
| **AI / LLM Runtime** | Ollama | `llama3.2` (default via `OLLAMA_MODEL`) | Natural-language intent extraction & message translation |
| **ETL / Data** | pandas / numpy | `3.1.0` / `2.5.4` | DataFrame extraction, cleaning, ClickHouse loading |
| **Frontend Core** | Vanilla HTML5 + JS | `static/index.html`, `static/app.js` | Single-page analytics dashboard |
| **Styling** | Tailwind CSS | CDN (`cdn.tailwindcss.com`) | Dark glassmorphism UI & responsive grid |
| **Charts** | Chart.js | CDN (`cdn.jsdelivr.net/npm/chart.js`) | Bar/Column & Doughnut visualizations |
| **Icons** | Lucide | CDN (`unpkg.com/lucide@latest`) | Vector UI icons |
| **i18n** | `i18next` | `23.16.8` (CDN + offline fallback) | 22-language translation & RTL support |
| **Testing** | `pytest` + `httpx` | `pytest` (`requirements.txt`) | API & integration testing |

### Clarifications on Technologies
- **Not React**: Despite earlier/external templates mentioning React, the actual implemented frontend is **vanilla HTML + JavaScript** (`static/index.html`, `static/app.js`, `static/i18n/i18n.js`, `static/cursor.js`). There is no `package.json` or `node_modules`.
- **WSL2**: ClickHouse runs inside **WSL2** on Windows (`wsl -u root service clickhouse-server start` in `start_demo.ps1`).

---

## 2. Complete Project Folder Structure

```text
e:\tec_ai_dashboard\
├── api.py                                  # FastAPI entrypoint, CORS, router mounting, /static mount
├── requirements.txt                        # Pinned Python dependencies
├── start_demo.ps1                          # Windows PowerShell launcher (WSL2 ClickHouse + Ollama check + Uvicorn + browser)
├── .env.example                            # Environment variable template (no secrets)
├── app/
│   ├── database/
│   │   └── clickhouse.py                   # ClickHouse client factory (get_clickhouse_client)
│   ├── routes/
│   │   ├── analytics.py                    # GET /health, /languages/top, /population/top
│   │   ├── dashboard.py                    # GET / and GET /dashboard (serves static/index.html with no-store)
│   │   └── query.py                        # POST /ask (NLP intent -> parameterized ClickHouse SQL)
│   └── services/
│       └── query_service.py                # Ollama integration, QueryIntent Pydantic model, translate_text()
├── data/
│   ├── aggregate_codes.json                # World Bank aggregate/region codes to exclude
│   ├── country_codes.json                  # Sovereign country ISO3 codes used for population rankings
│   ├── economy_codes.json                  # World Bank economy codes
│   └── world_bank_population_2025.csv      # 2025 population dataset
├── docs/
│   └── PROJECT_STATUS_AND_COMPLETION_REPORT.md
├── scripts/
│   ├── inspection/
│   │   ├── inspect_india_languages.py      # Inspects Indian language records
│   │   └── inspect_language_areas.py       # Inspects area_name values
│   ├── setup/
│   │   ├── check_world_bank_metadata.py    # Checks World Bank metadata
│   │   ├── create_demo_tables.py           # Creates demo_analytics DB & MergeTree tables in ClickHouse
│   │   ├── fetch_population_2025.py        # Fetches/prepares 2025 World Bank population data
│   │   ├── integrate_databases.py          # Reads PostgreSQL & MySQL, validates nulls/years
│   │   ├── load_demo_data.py               # Truncates & loads PG + MySQL DataFrames into ClickHouse
│   │   └── replace_mysql_population.py     # Replaces MySQL country_population table
│   ├── testing/
│   │   ├── test_clickhouse.py              # Direct ClickHouse connectivity check
│   │   ├── test_demo_queries.py            # Direct ClickHouse query checks
│   │   ├── test_intents.py                 # Tests understand_question() against Ollama
│   │   ├── test_mysql.py                   # Direct MySQL connectivity check
│   │   ├── test_ollama.py                  # Direct Ollama /api/generate check
│   │   └── test_postgres.py                # Direct PostgreSQL connectivity check
│   └── validation/
│       └── validate_language_codes.py      # Validates language_code hierarchy (e.g. % 1000 == 0)
├── static/
│   ├── index.html                          # Main dashboard UI, fonts, RTL CSS, language selector, cursor markup
│   ├── app.js                              # Dashboard state, API calls, Chart.js rendering, table/CSV, i18n wiring
│   ├── cursor.js                           # Custom animated dot + delayed trailing ring cursor
│   ├── favicon.svg                         # App icon
│   └── i18n/
│       ├── i18n.js                         # TerraStatsI18n (22 languages, RTL, localStorage, i18next + fallback)
│       └── locales/                        # 22 JSON locale files (en, as, bn, brx, doi, gom, gu, hi, kn, ks,
│                                           # mai, ml, mni, mr, ne, or, pa, sa, sat, sd, ta, te)
└── tests/
    └── test_api.py                         # FastAPI TestClient suite (11 tests)
```

---

## 3. Security & Configuration

- **Environment Variables**: Loaded via `python-dotenv` (`load_dotenv()` in `api.py` and setup scripts). Variable names:
  - PostgreSQL: `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, `PGPASSWORD`
  - MySQL: `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`
  - ClickHouse: `CLICKHOUSE_HOST`, `CLICKHOUSE_PORT`, `CLICKHOUSE_USER`, `CLICKHOUSE_PASSWORD`
  - Ollama: `OLLAMA_URL`, `OLLAMA_MODEL`
- **SQL Injection Prevention**: All user-derived values (`entity`, `limit`, `codes`) in `app/routes/query.py` and `app/routes/analytics.py` are passed as **ClickHouse parameterized query parameters** (`{entity:String}`, `{limit:UInt32}`, `{codes:Array(String)}`). Sort order is strictly whitelisted (`"ASC"` if `intent.order == "asc"` else `"DESC"`).
- **Input Validation**: Empty questions and limits outside `1..50` are rejected with HTTP `400`.
- **XSS Prevention**: `static/app.js` uses `escapeHtml()` before inserting user/backend text into `innerHTML`.
- **Known Security Limitations**:
  - `CORSMiddleware` in `api.py` is configured with `allow_origins=["*"]` (appropriate for local demo, should be restricted in production).
  - No authentication/authorization layer on `/ask` or `/dashboard`.
