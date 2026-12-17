# Frontend and Backend Documentation

## 1. Backend Architecture (`api.py` & `app/`)

- **`api.py`**:
  - Loads `.env` via `load_dotenv()`.
  - Initializes `FastAPI(title="Demo Data Integration API")`.
  - Mounts `dashboard_router`, `query_router`, and `analytics_router`.
  - Configures `CORSMiddleware` (`allow_origins=["*"]`).
  - Mounts `static/` at `/static`.
- **`app/database/clickhouse.py`**:
  - `get_clickhouse_client()` reads `CLICKHOUSE_HOST`, `CLICKHOUSE_PORT`, `CLICKHOUSE_USER`, `CLICKHOUSE_PASSWORD`.
- **`app/services/query_service.py`**:
  - `QueryIntent` (Pydantic `BaseModel`):
    - `category`: `Literal["language", "population", "unknown"]`
    - `limit`: `int` (default `10`, clamped `1..50`)
    - `entity`: `Optional[str]`
    - `entity_type`: `Optional[Literal["country", "state", "language"]]`
    - `order`: `Literal["asc", "desc"]` (default `"desc"`)
    - `needs_clarification`: `bool` (default `False`)
    - `clarification_question`: `Optional[str]`
  - `understand_question(question: str) -> QueryIntent`:
    - Calls `OLLAMA_URL` (`llama3.2`, `temperature: 0`, `format: "json"`, `timeout: 120`).
    - Post-processes ranking queries, `top N` / `bottom N` regexes, and singular `most/least populated country` queries.
  - `translate_text(text: str, language: str = "en") -> str`:
    - Translates dynamic AI clarification messages into the target language via Ollama when `language != "en"`, falling back to `text` on error.

---

## 2. Frontend Architecture (`static/`)

The frontend is a **vanilla HTML5 + Tailwind CSS + Chart.js + JavaScript** single-page dashboard:

- **`static/index.html`**:
  - Dark glassmorphism theme (`#060913` background, `.glass-card` panels).
  - Loads Google Fonts for `Inter`, `JetBrains Mono`, and 12 Indian/Arabic script families (`Noto Sans Devanagari`, `Bengali`, `Gujarati`, `Gurmukhi`, `Kannada`, `Malayalam`, `Oriya`, `Tamil`, `Telugu`, `Ol Chiki`, `Meetei Mayek`, `Noto Naskh Arabic`).
  - Includes `[dir="rtl"]` CSS rules for Kashmiri (`ks`) and Sindhi (`sd`).
  - Navbar: Brand title, Quick Dataset Tabs (`India Languages`, `World Population`), and `#language-select` (22 languages).
  - AI Command Bar: Search input, `Run Query` button, recent query history chips, and 5 suggested query buttons (which send English `data-query` strings to `/ask`).
  - Results Workspace: Metadata pills, 4-card KPI strip, single-entity Hero Spotlight card, dual Chart.js grid (Horizontal/Column Bar + Doughnut), and filterable Detailed Records table with CSV export.

- **`static/app.js`**:
  - State: `barChartInstance`, `doughnutChartInstance`, `currentPayload`, `currentBarOrientation` (`"y"` or `"x"`), `currentMessageState`, `queryHistory` (max 4).
  - `boot()` initializes `TerraStatsI18n.init()`, syncs `#language-select`, and loads `loadQuickDataset("language")`.
  - `renderDashboard(payload, { preserveFilter })` renders KPIs, meta pills, hero card (when `rows.length === 1`) or charts (when `rows.length > 1`), and table.
  - `BACKEND_MESSAGE_KEY_MAP` + `resolveBackendMessage()` maps known backend/clarification messages to local i18n keys for instant translation.

- **`static/i18n/i18n.js` & `static/i18n/locales/*.json`**:
  - `TerraStatsI18n` wraps `i18next` (`23.16.8`) with an offline-safe fallback resolver, `localStorage` persistence (`terrastats_lang`), `document.documentElement.lang` & `dir` updates, and `localizeEntity(rawValue, category)` for translating language, area, and country display labels.
  - 22 complete locale JSON files (`131` keys each).

- **`static/cursor.js`**:
  - Custom animated cursor (`#custom-cursor-dot` + `#custom-cursor-ring`) using `requestAnimationFrame` and `translate3d`.
  - Automatically disabled on touch devices (`pointer: coarse`, `hover: none`) and `prefers-reduced-motion: reduce`.
