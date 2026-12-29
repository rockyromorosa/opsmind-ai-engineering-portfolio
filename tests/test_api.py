import os
from fastapi.testclient import TestClient
from app.main import app
from app.retrieval import search_docs

client = TestClient(app)

def test_health(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["documents"] >= 10
    assert r.json()["ai_enabled"] is False


def test_homepage():
    r = client.get("/")
    assert r.status_code == 200
    assert "OpsMind AI" in r.text


def test_retrieval_order_id():
    matches = search_docs("Why is ORD-1048 on hold?")
    assert matches and matches[0]["id"] == "ORDER-1048"


def test_ask_returns_cited_fictional_records(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    r = client.post("/api/ask", json={"question": "Why is order ORD-1048 on hold?"})
    assert r.status_code == 200
    response = r.json()
    assert response["mode"] == "reference_only"
    assert response["sources"][0]["id"] == "ORDER-1048"
    assert "inventory reservation" in response["answer"]


def test_unknown_question():
    r = client.post("/api/ask", json={"question": "quasar zebra plutonium"})
    assert r.status_code == 200
    assert r.json()["mode"] == "no_match"
    assert r.json()["sources"] == []


def test_input_validation():
    assert client.post("/api/ask", json={"question": "hi"}).status_code == 422
    assert client.post("/api/ask", json={"question": "x" * 601}).status_code == 422


def test_document_index():
    r = client.get("/api/documents")
    assert r.status_code == 200
    assert all("body" not in record for record in r.json())
