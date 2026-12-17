from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

router = APIRouter()

BASE_DIR = Path(__file__).resolve().parents[2]
STATIC_DIR = BASE_DIR / "static"


@router.get("/")
def home():
    return {"message": "Demo Data Integration API is running"}


@router.get("/dashboard")
def serve_dashboard():
    index_file = STATIC_DIR / "index.html"

    if not index_file.exists():
        raise HTTPException(
            status_code=404, detail="Dashboard UI not found. Create static/index.html first."
        )

    return FileResponse(
        str(index_file),
        headers={"Cache-Control": "no-store, no-cache, must-revalidate"},
    )
