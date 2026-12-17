import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest
import requests
from fastapi import HTTPException

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.services import query_service  # noqa: E402
from app.services.query_service import QueryIntent, resolve_entity, understand_question  # noqa: E402


@pytest.fixture(autouse=True)
def clear_entity_cache():
    query_service._ENTITY_CACHE.clear()
    yield
    query_service._ENTITY_CACHE.clear()


def test_resolve_entity_fuzzy_maharastra(monkeypatch):
    mock_result = MagicMock()
    mock_result.result_rows = [("MAHARASHTRA",), ("KARNATAKA",), ("GUJARAT",)]
    mock_client = MagicMock()
    mock_client.query.return_value = mock_result
    monkeypatch.setattr(query_service, "get_clickhouse_client", lambda: mock_client)

    intent = QueryIntent(category="language", entity="Maharastra", entity_type="state")
    resolved = resolve_entity(intent)

    assert resolved.needs_clarification is False
    assert resolved.entity == "MAHARASHTRA"
    assert mock_client.query.call_count == 1

    # Second call uses in-memory cache
    intent2 = QueryIntent(category="language", entity="karnataka", entity_type="state")
    resolved2 = resolve_entity(intent2)
    assert resolved2.entity == "KARNATAKA"
    assert mock_client.query.call_count == 1


def test_resolve_entity_no_confident_match_suggests_closest(monkeypatch):
    monkeypatch.setattr(
        query_service,
        "get_known_entities",
        lambda _: ["MAHARASHTRA", "KARNATAKA", "TAMIL NADU"],
    )

    intent = QueryIntent(category="language", entity="Mahra", entity_type="state")
    resolved = resolve_entity(intent)

    assert resolved.needs_clarification is True
    assert "MAHARASHTRA" in (resolved.clarification_question or "")


def test_fallback_when_ollama_unreachable(monkeypatch):
    def fail_post(*args, **kwargs):
        raise requests.ConnectionError("Ollama down")

    monkeypatch.setattr(query_service.requests, "post", fail_post)
    monkeypatch.setattr(query_service, "get_known_entities", lambda _: ["India", "China"])

    lang_intent = understand_question("Show top 5 languages")
    assert lang_intent.category == "language"
    assert lang_intent.limit == 5

    country_intent = understand_question("Top 10 countries")
    assert country_intent.category == "population"
    assert country_intent.limit == 10

    pop_intent = understand_question("population of India")
    assert pop_intent.category == "population"
    assert pop_intent.entity == "India"
    assert pop_intent.limit == 1


def test_fallback_when_ollama_returns_invalid_json(monkeypatch):
    mock_resp = MagicMock()
    mock_resp.raise_for_status.return_value = None
    mock_resp.json.return_value = {"response": "not-json"}

    monkeypatch.setattr(query_service.requests, "post", lambda *a, **kw: mock_resp)

    intent = understand_question("top 7 languages")
    assert intent.category == "language"
    assert intent.limit == 7


def test_unmatched_question_still_raises_503_when_ollama_down(monkeypatch):
    def fail_post(*args, **kwargs):
        raise requests.ConnectionError("Ollama down")

    monkeypatch.setattr(query_service.requests, "post", fail_post)

    with pytest.raises(HTTPException) as exc:
        understand_question("Tell me something random")
    assert exc.value.status_code == 503
