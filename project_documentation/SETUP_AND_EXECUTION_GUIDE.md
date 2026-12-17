# Setup and Execution Guide (Windows)

## 1. Prerequisites
- **Python 3.10+** (developed on Python 3.14)
- **PostgreSQL** (running on `localhost:5432`, database `language_data` with `language_statistics` table)
- **MySQL** (running on `localhost:3306`, database `tec_project` with `country_population` table)
- **WSL2 (Ubuntu)** with **ClickHouse Server** installed (`service clickhouse-server start`, HTTP port `8123`)
- **Ollama** installed on Windows (`http://localhost:11434`) with `llama3.2` pulled:
  ```powershell
  ollama pull llama3.2
  ```

## 2. Python Virtual Environment & Dependencies
```powershell
cd <project_root>
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 3. Environment Configuration
Copy `.env.example` to `.env` and fill in your local credentials:
```powershell
Copy-Item .env.example .env
```
Required variables in `.env`:
- `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, `PGPASSWORD`
- `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`
- `CLICKHOUSE_HOST`, `CLICKHOUSE_PORT`, `CLICKHOUSE_USER`, `CLICKHOUSE_PASSWORD`
- `OLLAMA_URL`, `OLLAMA_MODEL`

## 4. Database Initialization & ETL
1. Ensure ClickHouse is running in WSL2:
   ```powershell
   wsl -u root service clickhouse-server start
   ```
2. Create ClickHouse `demo_analytics` tables:
   ```powershell
   .\.venv\Scripts\python.exe scripts\setup\create_demo_tables.py
   ```
3. Load data from PostgreSQL and MySQL into ClickHouse:
   ```powershell
   .\.venv\Scripts\python.exe scripts\setup\load_demo_data.py
   ```

## 5. Starting the Application
Use the automated PowerShell launcher:
```powershell
.\start_demo.ps1
```
Or start manually:
```powershell
.\.venv\Scripts\python.exe -m uvicorn api:app --host 127.0.0.1 --port 8000 --reload
```
Then open `http://127.0.0.1:8000/dashboard` in your browser.

## 6. Common Errors & Solutions
- **ClickHouse Connection Timeout (`localhost:8123`)**: Run `wsl -u root service clickhouse-server start` and keep WSL2 awake.
- **Ollama 503 (`Unable to contact Ollama`)**: Start the Ollama desktop app or run `ollama serve`, and verify `ollama list` shows `llama3.2`.
- **Stale UI in Browser**: Do a hard refresh (`Ctrl+Shift+R`) to bypass browser cache.
