import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from api import app  # noqa: E402

client = TestClient(app)


@pytest.mark.live
def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_dashboard_route():
    response = client.get("/dashboard")
    assert response.status_code == 200
    assert "TerraStats AI — Population & Language Intelligence" in response.text


@pytest.mark.live
def test_ask_top_5_languages():
    response = client.post("/ask", json={"question": "Show the top 5 languages by speakers."})
    assert response.status_code == 200
    body = response.json()
    assert body["category"] == "language"
    assert len(body["data"]) == 5
    assert body["data"][0]["language"].upper() == "HINDI"


@pytest.mark.live
def test_ask_top_10_languages():
    response = client.post("/ask", json={"question": "Show the top 10 languages by speakers."})
    assert response.status_code == 200
    body = response.json()
    assert body["category"] == "language"
    assert len(body["data"]) == 10


@pytest.mark.live
def test_ask_top_5_countries():
    response = client.post("/ask", json={"question": "Show the top 5 most populated countries."})
    assert response.status_code == 200
    body = response.json()
    assert body["category"] == "population"
    assert len(body["data"]) == 5
    assert body["data"][0]["country"] == "India"


@pytest.mark.live
def test_ask_specific_country_india():
    response = client.post("/ask", json={"question": "Show the population of India."})
    assert response.status_code == 200
    body = response.json()
    assert body["category"] == "population"
    assert len(body["data"]) == 1
    assert body["data"][0]["country"] == "India"


@pytest.mark.live
def test_ask_specific_state_maharashtra():
    response = client.post("/ask", json={"question": "What languages are spoken in Maharashtra?"})
    assert response.status_code == 200
    body = response.json()
    assert body["category"] == "language"
    assert body["area"].upper() == "MAHARASHTRA"
    assert len(body["data"]) > 0


@pytest.mark.live
def test_ask_specific_subdialect_bhojpuri():
    response = client.post("/ask", json={"question": "How many people speak Bhojpuri?"})
    assert response.status_code == 200
    body = response.json()
    assert body["category"] == "language"
    assert len(body["data"]) == 1
    assert body["data"][0]["language"].upper() == "BHOJPURI"


@pytest.mark.live
def test_ask_unknown_topics():
    for question in ["What is the weather in Delhi?", "Who directed the movie Inception?"]:
        response = client.post("/ask", json={"question": question})
        assert response.status_code == 200
        body = response.json()
        assert body["category"] == "unknown"
        assert "Indian language statistics" in body["message"]


def test_ask_empty_question_rejected():
    response = client.post("/ask", json={"question": "   "})
    assert response.status_code == 400


@pytest.mark.live
def test_ask_limit_over_50_rejected():
    response = client.post("/ask", json={"question": "Show the top 100 most populated countries."})
    assert response.status_code == 400
