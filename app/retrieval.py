"""Transparent baseline keyword retrieval over fictional local documents.

This is deliberately not vector search. The roadmap introduces embeddings later.
"""
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "knowledge_base.json"
STOPWORDS = {"a", "an", "the", "is", "are", "in", "to", "of", "and", "for", "with", "on", "it", "me", "what", "why", "how", "does", "do", "can", "i", "my", "please", "about", "could", "be", "was", "not", "its", "we", "this", "that", "from"}


def tokenize(text: str) -> set[str]:
    raw = set(re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower())) - STOPWORDS
    # A few transparent, domain-specific synonyms to improve the offline baseline.
    # This is not embedding-based semantic retrieval or a general stemmer.
    forms = {"investigation": "investigate", "investigating": "investigate",
             "holds": "hold", "orders": "order", "refunds": "refund",
             "returns": "return"}
    return {forms.get(token, token) for token in raw}


@lru_cache(maxsize=1)
def load_docs() -> list[dict]:
    with DATA_FILE.open(encoding="utf-8") as handle:
        return json.load(handle)


def search_docs(query: str, *, limit: int = 3) -> list[dict]:
    terms = tokenize(query)
    if not terms:
        return []
    matches = []
    for doc in load_docs():
        ids = tokenize(doc["id"])
        title = tokenize(doc["title"])
        body = tokenize(doc["body"])
        score = sum(8 if term in ids else 4 if term in title else 1 if term in body else 0 for term in terms)
        if score > 0:
            matches.append((score, doc))
    matches.sort(key=lambda item: (-item[0], item[1]["id"]))
    return [{**doc, "score": score} for score, doc in matches[:limit]]
