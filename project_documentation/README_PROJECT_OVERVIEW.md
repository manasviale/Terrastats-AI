# TerraStats AI — Population & Language Intelligence

## 1. Project Overview

**TerraStats AI** (originally bootstrapped as *Demo Data Integration API* / *PulseBI*) is a full-stack, AI-powered demographic and linguistic analytics platform. It unifies disparate relational data sources—Indian Census 2011 mother-tongue language statistics stored in **PostgreSQL** and World Bank 2025 country population estimates stored in **MySQL**—into a high-speed **ClickHouse** analytical warehouse, and exposes them through a **FastAPI** backend and an interactive, 22-language **vanilla HTML/Tailwind/Chart.js** dashboard.

### Problem It Solves
1. **Fragmented Data Silos**: Demographic and linguistic datasets live in separate OLTP databases (PostgreSQL and MySQL) with different schemas and connection drivers.
2. **Technical Barrier to Analytics**: Non-technical users cannot write SQL queries to explore state-level language distributions, sub-dialect speaker counts, or global population rankings.
3. **Linguistic Accessibility**: Standard analytics dashboards are English-only, excluding regional and native Indian language speakers.

### Main Objectives
- Consolidate PostgreSQL and MySQL datasets into ClickHouse (`demo_analytics`) for fast columnar analytical queries.
- Provide a natural-language query interface powered by a local LLM (**Ollama + Llama 3.2**) that translates plain English questions into structured, validated, parameterized ClickHouse SQL queries.
- Deliver an interactive visual dashboard with KPI cards, dual charts (horizontal/column bar + doughnut), searchable/filterable tables, and CSV export.
- Support **22 languages** (English + 21 Indian languages, including RTL support for Kashmiri and Sindhi) with instant client-side switching.

### Target Users
- **Data Analysts & Researchers**: Exploring Indian Census 2011 linguistic diversity and World Bank 2025 population estimates.
- **Policy Makers & Educators**: Comparing state-wise mother-tongue distributions and global population rankings.
- **Non-Technical Stakeholders**: Asking natural-language questions without knowing SQL.

### Key Features
- **Natural-Language Analytics (`POST /ask`)**: Ask questions like *"What languages are spoken in Maharashtra?"* or *"Show the top 10 most populated countries"*.
- **Quick Dataset Tabs**: One-click switching between *India Languages* (`/languages/top?limit=8`) and *World Population* (`/population/top?limit=8`).
- **Interactive Visualizations**: Chart.js horizontal/vertical bar chart toggle + proportional doughnut chart + single-entity hero spotlight card.
- **Detailed Records Table**: Live text filtering (matching both raw English and localized entity names) and one-click CSV export.
- **22-Language Multilingual UI**: English + 21 Indian languages (`en`, `as`, `bn`, `brx`, `doi`, `gom`, `gu`, `hi`, `kn`, `ks`, `mai`, `ml`, `mni`, `mr`, `ne`, `or`, `pa`, `sa`, `sat`, `sd`, `ta`, `te`) powered by `i18next` with `localStorage` persistence and RTL support (`ks`, `sd`).
- **Custom Animated Cursor**: Lightweight `requestAnimationFrame` dot + delayed trailing ring (`static/cursor.js`), disabled automatically on touch devices and `prefers-reduced-motion: reduce`.

### Complete Technology Stack (Summary)
- **Frontend**: Vanilla HTML5, Tailwind CSS (CDN), Chart.js (CDN), Lucide Icons (CDN), `i18next` `23.16.8` (CDN + local fallback), Vanilla JavaScript (`static/app.js`, `static/i18n/i18n.js`, `static/cursor.js`).
- **Backend**: Python 3.14, FastAPI `0.162.0`, Uvicorn `0.54.0`, Pydantic `2.14.1`, `python-dotenv` `1.2.4`.
- **AI / LLM**: Ollama (`http://localhost:11434/api/generate`), `llama3.2` (configurable via `OLLAMA_MODEL`).
- **Databases**: PostgreSQL (`psycopg` `3.3.6`), MySQL (`mysql-connector-python` `26.10.0`), ClickHouse (`clickhouse-connect` `1.11.0`, running in WSL2 on Windows).
- **ETL & Data**: `pandas` `3.1.0`, `numpy` `2.5.4`, `requests` `2.34.2`, World Bank API / CSV (`data/world_bank_population_2025.csv`).
- **Testing**: `pytest`, `fastapi.testclient.TestClient`, `httpx`.
