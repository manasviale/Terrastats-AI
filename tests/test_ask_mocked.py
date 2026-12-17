import sys
from pathlib import Path
from unittest.mock import MagicMock

from fastapi import HTTPException
from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from api import app  # noqa: E402
from app.services.query_service import QueryIntent  # noqa: E402

client = TestClient(app)


def _mock_clickhouse(rows):
    mock_result = MagicMock()
    mock_result.result_rows = rows
    mock_client = MagicMock()
    mock_client.query.return_value = mock_result
    return mock_client


def test_ask_language_ranking(monkeypatch):
    intent = QueryIntent(category="language", limit=5, order="desc")
    mock_ch = _mock_clickhouse([("HINDI", 528347193, "INDIA"), ("BENGALI", 97237669, "INDIA")])

    monkeypatch.setattr("app.routes.query.understand_question", lambda q: intent)
    monkeypatch.setattr("app.routes.query.get_clickhouse_client", lambda: mock_ch)

    res = client.post("/ask", json={"question": "Show top 5 languages"})
    assert res.status_code == 200
    body = res.json()
    assert body["category"] == "language"
    assert body["area"] == "India"
    assert body["year"] == 2011
    assert body["count"] == 2
    assert body["data"][0] == {"language": "HINDI", "speakers": 528347193}
    mock_ch.close.assert_called_once()


def test_ask_population_ranking(monkeypatch):
    intent = QueryIntent(category="population", limit=5, order="desc")
    mock_ch = _mock_clickhouse([("India", 1463865525, 2025), ("China", 1408280000, 2025)])

    monkeypatch.setattr("app.routes.query.understand_question", lambda q: intent)
    monkeypatch.setattr("app.routes.query.get_clickhouse_client", lambda: mock_ch)

    res = client.post("/ask", json={"question": "Top 5 countries by population"})
    assert res.status_code == 200
    body = res.json()
    assert body["category"] == "population"
    assert body["count"] == 2
    assert body["data"][0] == {"country": "India", "population": 1463865525, "year": 2025}
    mock_ch.close.assert_called_once()


def test_ask_single_country(monkeypatch):
    intent = QueryIntent(
        category="population",
        limit=1,
        entity="India",
        entity_type="country",
        order="desc",
    )
    mock_ch = _mock_clickhouse([("India", 1463865525, 2025)])

    monkeypatch.setattr("app.routes.query.understand_question", lambda q: intent)
    monkeypatch.setattr("app.routes.query.get_clickhouse_client", lambda: mock_ch)

    res = client.post("/ask", json={"question": "Population of India"})
    assert res.status_code == 200
    body = res.json()
    assert body["category"] == "population"
    assert body["entity"] == "India"
    assert body["count"] == 1
    assert body["data"] == [{"country": "India", "population": 1463865525, "year": 2025}]


def test_ask_state_languages(monkeypatch):
    intent = QueryIntent(
        category="language",
        limit=10,
        entity="Maharashtra",
        entity_type="state",
        order="desc",
    )
    mock_ch = _mock_clickhouse([("MARATHI", 77461172, "MAHARASHTRA")])

    monkeypatch.setattr("app.routes.query.understand_question", lambda q: intent)
    monkeypatch.setattr("app.routes.query.get_clickhouse_client", lambda: mock_ch)

    res = client.post("/ask", json={"question": "Languages in Maharashtra"})
    assert res.status_code == 200
    body = res.json()
    assert body["category"] == "language"
    assert body["area"] == "MAHARASHTRA"
    assert body["entity"] == "Maharashtra"
    assert body["data"] == [{"language": "MARATHI", "speakers": 77461172}]


def test_ask_needs_clarification_english(monkeypatch):
    intent = QueryIntent(
        category="population",
        needs_clarification=True,
        clarification_question="Which countries do you want to see?",
    )
    translate_mock = MagicMock()

    monkeypatch.setattr("app.routes.query.understand_question", lambda q: intent)
    monkeypatch.setattr("app.routes.query.translate_text", translate_mock)

    res = client.post("/ask", json={"question": "countries"})
    assert res.status_code == 200
    body = res.json()
    assert body["needs_clarification"] is True
    assert body["message"] == "Which countries do you want to see?"
    translate_mock.assert_not_called()


def test_ask_needs_clarification_hindi_calls_translate(monkeypatch):
    intent = QueryIntent(
        category="population",
        needs_clarification=True,
        clarification_question="Which countries do you want to see?",
    )
    translate_mock = MagicMock(return_value="आप कौन से देश देखना चाहते हैं?")

    monkeypatch.setattr("app.routes.query.understand_question", lambda q: intent)
    monkeypatch.setattr("app.routes.query.translate_text", translate_mock)

    res = client.post("/ask", json={"question": "countries", "language": "hi"})
    assert res.status_code == 200
    body = res.json()
    assert body["needs_clarification"] is True
    assert body["message"] == "आप कौन से देश देखना चाहते हैं?"
    translate_mock.assert_called_once_with("Which countries do you want to see?", "hi")


def test_ask_unknown_category(monkeypatch):
    intent = QueryIntent(category="unknown")
    monkeypatch.setattr("app.routes.query.understand_question", lambda q: intent)

    res = client.post("/ask", json={"question": "What is the weather?"})
    assert res.status_code == 200
    body = res.json()
    assert body["category"] == "unknown"
    assert body["needs_clarification"] is False
    assert "Indian language statistics" in body["message"]


def test_ask_empty_question_400():
    res = client.post("/ask", json={"question": "   "})
    assert res.status_code == 400


def test_ask_limit_above_50_400(monkeypatch):
    intent = QueryIntent(category="population", limit=51)
    monkeypatch.setattr("app.routes.query.understand_question", lambda q: intent)

    res = client.post("/ask", json={"question": "Top 51 countries"})
    assert res.status_code == 400


def test_ask_ollama_connection_failure_503(monkeypatch):
    def raise_503(_):
        raise HTTPException(status_code=503, detail="Unable to contact Ollama.")

    monkeypatch.setattr("app.routes.query.understand_question", raise_503)

    res = client.post("/ask", json={"question": "Top 5 languages"})
    assert res.status_code == 503


def test_ask_invalid_ollama_output_502(monkeypatch):
    def raise_502(_):
        raise HTTPException(status_code=502, detail="Ollama returned an invalid interpretation.")

    monkeypatch.setattr("app.routes.query.understand_question", raise_502)

    res = client.post("/ask", json={"question": "Top 5 languages"})
    assert res.status_code == 502


def test_ask_clickhouse_failure_500(monkeypatch):
    intent = QueryIntent(category="language", limit=5)
    mock_ch = MagicMock()
    mock_ch.query.side_effect = RuntimeError("ClickHouse down")

    monkeypatch.setattr("app.routes.query.understand_question", lambda q: intent)
    monkeypatch.setattr("app.routes.query.get_clickhouse_client", lambda: mock_ch)

    res = client.post("/ask", json={"question": "Top 5 languages"})
    assert res.status_code == 500
    mock_ch.close.assert_called_once()
