# System Architecture — TerraStats AI

## 1. High-Level Architecture

TerraStats AI follows a **3-tier analytical architecture**:
1. **OLTP Source Layer**: PostgreSQL (Indian Census 2011 language statistics) and MySQL (World Bank 2025 country population).
2. **ETL & OLAP Warehouse Layer**: Python/pandas ETL scripts (`scripts/setup/load_demo_data.py`) extract from PostgreSQL & MySQL and load into **ClickHouse** (`demo_analytics` database, `MergeTree` engine) running in WSL2.
3. **Application & AI Layer**: **FastAPI** (`api.py`) serves the static dashboard (`static/index.html`) and REST endpoints (`/health`, `/languages/top`, `/population/top`, `/ask`). Natural-language questions sent to `POST /ask` are interpreted by **Ollama (`llama3.2`)** into a validated Pydantic `QueryIntent`, which selects and executes a parameterized ClickHouse SQL query.

## 2. Architecture Diagram

```mermaid
flowchart TB
    User["User Browser (22 Languages + RTL + Custom Cursor)"]
    
    subgraph Frontend["Frontend (static/)"]
        HTML["index.html (Tailwind + Fonts + RTL CSS)"]
        JS["app.js (State + Chart.js + Table + CSV)"]
        I18N["i18n/i18n.js + 22 locales/*.json"]
        CUR["cursor.js (rAF Dot & Ring)"]
    end

    subgraph Backend["FastAPI Backend (api.py)"]
        DASH["routes/dashboard.py (/ & /dashboard)"]
        ANA["routes/analytics.py (/health, /languages/top, /population/top)"]
        QRY["routes/query.py (POST /ask)"]
        SVC["services/query_service.py (QueryIntent + translate_text)"]
        CH_CLI["database/clickhouse.py (get_clickhouse_client)"]
    end

    subgraph AI["Local LLM"]
        OLLAMA["Ollama (localhost:11434) - llama3.2"]
    end

    subgraph DataLayer["Databases & ETL"]
        PG["PostgreSQL (language_data.language_statistics)"]
        MYSQL["MySQL (tec_project.country_population)"]
        ETL["scripts/setup/load_demo_data.py (pandas ETL)"]
        CH["ClickHouse in WSL2 (demo_analytics)"]
    end

    User <-->|"HTTP / JSON"| Frontend
    HTML --> JS
    HTML --> I18N
    HTML --> CUR
    JS -->|"GET /languages/top, /population/top"| ANA
    JS -->|"POST /ask"| QRY
    User -->|"GET /dashboard"| DASH
    QRY --> SVC
    SVC <-->|"HTTP POST /api/generate"| OLLAMA
    QRY --> CH_CLI
    ANA --> CH_CLI
    CH_CLI <-->|"clickhouse-connect (HTTP 8123)"| CH
    PG -->|"psycopg"| ETL
    MYSQL -->|"mysql-connector-python"| ETL
    ETL -->|"insert_df"| CH
```

## 3. Request Execution Flow (`POST /ask`)
1. User enters a question in the dashboard search bar (or clicks a suggested query chip, which sends its English `data-query` string) along with the active UI `language` code.
2. `POST /ask` validates non-empty `question`, then calls `understand_question(question)` in `app/services/query_service.py`.
3. `understand_question()` sends a structured few-shot prompt to Ollama (`llama3.2`, `temperature: 0`, `format: "json"`), parses the JSON into `QueryIntent`, and applies deterministic post-processing rules (e.g., ranking query detection, `top N` / `bottom N` regex extraction, clamping `limit` to `50`).
4. If `intent.needs_clarification` is `True`:
   - If `request.language != "en"`, `translate_text()` translates `intent.clarification_question` via Ollama.
   - Returns `{question, category, needs_clarification: true, message}`.
5. If `intent.category == "unknown"`, returns a standard helpful guidance message.
6. Otherwise, `app/routes/query.py` opens a ClickHouse client, runs the appropriate parameterized SQL query against `demo_analytics.demo_country_population` or `demo_analytics.demo_language_statistics`, and returns `{question, category, entity/area, year, count, data}`.
7. `static/app.js` receives the JSON, localizes entity display labels via `TerraStatsI18n.localizeEntity()`, updates KPI cards, renders Chart.js bar/doughnut charts (or the single-entity hero card), and populates the filterable table.
