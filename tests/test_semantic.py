from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from app.semantic import cosine, search_semantic
from app.retrieval import load_docs

def test_cosine_unit():
    assert cosine([1,0],[1,0])==1.0
    assert cosine([1,0],[0,1])==0.0
    with pytest.raises(ValueError):cosine([1],[1,2])

def test_semantic_uses_embeddings(monkeypatch,tmp_path):
    import app.semantic as sem
    monkeypatch.setattr(sem,'CACHE',tmp_path)
    # The fake client supplies deterministic embeddings. No network/API charges.
    docs=load_docs()
    embeddings=[]
    for d in docs:
        embeddings.append([1.0,0.0] if d['id']=='ORDER-1048' else [0.0,1.0])
    query=[1.0,0.0]
    responses=[SimpleNamespace(data=[SimpleNamespace(index=i,embedding=e) for i,e in enumerate(embeddings)]),
               SimpleNamespace(data=[SimpleNamespace(index=0,embedding=query)])]
    fake=SimpleNamespace(embeddings=SimpleNamespace(create=Mock(side_effect=responses)))
    matches=search_semantic('Why is order blocked?',client=fake)
    assert matches[0]['id']=='ORDER-1048'
    assert fake.embeddings.create.call_count==2
    # Document vectors should be cached on disk after the first call.
    assert list(tmp_path.glob('*.json'))

def test_semantic_requires_key(monkeypatch):
    from app.semantic import embed_texts
    monkeypatch.delenv('OPENAI_API_KEY',raising=False)
    with pytest.raises(RuntimeError):embed_texts(['hello'])
