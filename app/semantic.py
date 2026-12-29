"""Optional embedding-based retrieval. Only enabled with an API key.

This is true vector similarity search, not keyword matching. Results and
embedding API calls use synthetic local records only; no customer data.
"""
from __future__ import annotations
import hashlib
import json
import math
import os
from pathlib import Path
from typing import Sequence
from .retrieval import load_docs

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / '.cache'

def cosine(a: Sequence[float], b: Sequence[float]) -> float:
    if len(a) != len(b) or not a:
        raise ValueError('Embeddings must have equal nonzero dimensions')
    dot = sum(x*y for x,y in zip(a,b))
    norm_a = math.sqrt(sum(x*x for x in a))
    norm_b = math.sqrt(sum(y*y for y in b))
    return dot/(norm_a*norm_b) if norm_a and norm_b else 0.0

def embed_texts(texts: list[str], *, client=None) -> list[list[float]]:
    if not os.getenv('OPENAI_API_KEY') and client is None:
        raise RuntimeError('Semantic retrieval needs an OpenAI API key')
    if client is None:
        from openai import OpenAI
        client = OpenAI(timeout=30.0)
    response = client.embeddings.create(
        model=os.getenv('OPENAI_EMBEDDING_MODEL','text-embedding-3-small'),
        input=texts,
    )
    return [item.embedding for item in sorted(response.data,key=lambda x:x.index)]

def _document_vectors(docs: list[dict], *, client=None) -> list[list[float]]:
    model = os.getenv('OPENAI_EMBEDDING_MODEL','text-embedding-3-small')
    payload = json.dumps({'model':model,'docs':docs},sort_keys=True)
    digest = hashlib.sha256(payload.encode()).hexdigest()[:20]
    filepath = CACHE / f'{digest}.json'
    if filepath.exists():
        return json.loads(filepath.read_text(encoding='utf-8'))
    vectors=embed_texts([f"{d['id']} {d['title']} {d['category']} {d['body']}" for d in docs],client=client)
    CACHE.mkdir(exist_ok=True)
    tmp=filepath.with_suffix('.tmp')
    tmp.write_text(json.dumps(vectors),encoding='utf-8')
    tmp.replace(filepath)
    return vectors

def search_semantic(query: str, *, limit: int=3, min_similarity: float=0.30, client=None) -> list[dict]:
    docs=load_docs()
    vectors=_document_vectors(docs,client=client)
    qvec=embed_texts([query],client=client)[0]
    ranked=sorted([(cosine(qvec,vec),doc) for vec,doc in zip(vectors,docs)],key=lambda x:-x[0])
    return [{**doc,'score':round(score,4)} for score,doc in ranked[:limit] if score>=min_similarity]
