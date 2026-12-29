import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.evaluation import evaluate

client=TestClient(app)

def test_api_docs():
    assert client.get('/docs').status_code==200
def test_readonly_health_flag(monkeypatch):
    monkeypatch.delenv('OPENAI_API_KEY',raising=False)
    assert client.get('/api/health').json()['read_only'] is True
def test_requested_semantic_fallback(monkeypatch):
    monkeypatch.delenv('OPENAI_API_KEY',raising=False)
    resp=client.post('/api/ask',json={'question':'Why ORD-1048 hold?','retrieval':'semantic'})
    assert resp.status_code==200
    assert resp.json()['retrieval']=='keyword'
    assert 'Semantic search unavailable' in resp.json()['warning']
def test_whitespace_rejected():
    assert client.post('/api/ask',json={'question':'      '}).status_code==422
def test_bad_retrieval_option():
    assert client.post('/api/ask',json={'question':'test query','retrieval':'magic'}).status_code==422
def test_model_answer_path(monkeypatch):
    monkeypatch.setenv('OPENAI_API_KEY','dummy-test-key')
    import app.semantic, app.llm
    monkeypatch.setattr(app.semantic,'search_semantic',lambda q: [])
    # Force keyword retrieval explicitly so this only tests model integration.
    monkeypatch.setattr(app.llm,'generate_answer',lambda q,docs:'Order on hold [ORDER-1048].')
    r=client.post('/api/ask',json={'question':'ORD-1048 hold','retrieval':'keyword'})
    assert r.status_code==200
    assert r.json()['mode']=='ai_generated'
def test_offline_benchmark():
    result=evaluate()
    assert result['cases']>=8
    assert 0<=result['top1_accuracy']<=1
