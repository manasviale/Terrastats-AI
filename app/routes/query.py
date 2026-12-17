import logging
import time

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.database.clickhouse import get_clickhouse_client
from app.repositories import (
    get_country_population,
    get_language_speakers,
    get_state_languages,
    get_top_countries,
    get_top_languages,
)
from app.services.query_service import translate_text, understand_question

logger = logging.getLogger(__name__)
router = APIRouter()


class QuestionRequest(BaseModel):
    question: str
    language: str = "en"


@router.post("/ask")
def ask_question(request: QuestionRequest):
    question = request.question.strip()
    logger.info("request path=/ask question_len=%d", len(question))

    if not question:
        raise HTTPException(status_code=400, detail="Please enter a question")

    intent = understand_question(question)

    if intent.needs_clarification:
        message = intent.clarification_question
        if request.language != "en" and message:
            message = translate_text(message, request.language)
        return {
            "question": question,
            "category": intent.category,
            "needs_clarification": True,
            "message": message,
        }

    if not 1 <= intent.limit <= 50:
        raise HTTPException(status_code=400, detail="Please request between 1 and 50 results")

    if intent.category == "unknown":
        return {
            "question": question,
            "category": "unknown",
            "needs_clarification": False,
            "message": (
                "I can help you explore country populations "
                "and Indian language statistics. "
                "Try asking about a country, population ranking, "
                "Indian language, or state."
            ),
        }

    client = None

    try:
        ch_t0 = time.perf_counter()
        client = get_clickhouse_client()

        if intent.category == "population":
            if intent.entity and intent.entity_type == "country":
                result = get_country_population(client, intent.entity)
            else:
                result = get_top_countries(
                    client,
                    _get_country_codes(),
                    intent.limit,
                    intent.order,
                )

            return {
                "question": question,
                "category": "population",
                "entity": intent.entity,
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

        # Category == "language"

        if intent.entity and intent.entity_type == "state":
            result = get_state_languages(client, intent.entity, intent.limit)
            resolved_area = result.result_rows[0][2] if result.result_rows else intent.entity

        elif intent.entity and intent.entity_type == "language":
            result = get_language_speakers(client, intent.entity, intent.limit)
            resolved_area = "India"

        else:
            result = get_top_languages(client, intent.limit)
            resolved_area = "India"

        return {
            "question": question,
            "category": "language",
            "area": resolved_area,
            "entity": intent.entity,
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

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(status_code=500, detail="Unable to retrieve clickhouse data") from exc

    finally:
        if client:
            client.close()
        logger.info(
            "clickhouse_query path=/ask elapsed_ms=%.1f",
            round((time.perf_counter() - ch_t0) * 1000, 1),
        )


def _get_country_codes():
    import json
    from pathlib import Path

    base_dir = Path(__file__).resolve().parents[2]
    country_codes_path = base_dir / "data" / "country_codes.json"

    with country_codes_path.open("r", encoding="utf-8") as file:
        return json.load(file)
