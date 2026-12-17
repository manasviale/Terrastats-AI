import json
from pathlib import Path

from fastapi import APIRouter, HTTPException

from app.database.clickhouse import get_clickhouse_client
from app.repositories import get_top_countries, get_top_languages

router = APIRouter()


BASE_DIR = Path(__file__).resolve().parents[2]
COUNTRY_CODES_PATH = BASE_DIR / "data" / "country_codes.json"

with COUNTRY_CODES_PATH.open("r", encoding="utf-8") as file:
    COUNTRY_CODES: list[str] = json.load(file)


@router.get("/health")
def health():
    client = None

    try:
        client = get_clickhouse_client()
        result = client.query("SELECT 1")

        return {
            "status": "healthy",
            "clickhouse": result.result_rows[0][0],
        }

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Unable to connect to ClickHouse. Check its status and credentials.",
        ) from exc

    finally:
        if client:
            client.close()


@router.get("/languages/top")
def top_languages(limit: int = 10):
    if not 1 <= limit <= 50:
        raise HTTPException(status_code=400, detail="Limit must be between 1 and 50")

    client = None

    try:
        client = get_clickhouse_client()
        result = get_top_languages(client, limit)

        return {
            "area": "India",
            "year": 2011,
            "count": len(result.result_rows),
            "data": [
                {
                    "language": row[0],
                    "speakers": row[1],
                }
                for row in result.result_rows
            ],
        }

    except Exception as exc:
        raise HTTPException(status_code=500, detail="Unable to retrieve language data") from exc

    finally:
        if client:
            client.close()


@router.get("/population/top")
def top_population(limit: int = 10):
    if not 1 <= limit <= 50:
        raise HTTPException(status_code=400, detail="Limit must be between 1 and 50")

    client = None

    try:
        client = get_clickhouse_client()
        result = get_top_countries(client, COUNTRY_CODES, limit)

        return {
            "count": len(result.result_rows),
            "data": [
                {
                    "country": row[0],
                    "population": row[1],
                    "year": row[2],
                }
                for row in result.result_rows
            ],
        }

    except Exception as exc:
        raise HTTPException(status_code=500, detail="Unable to retrieve population data") from exc

    finally:
        if client:
            client.close()
