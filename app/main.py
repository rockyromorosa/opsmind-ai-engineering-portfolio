"""OpsMind AI: read-only RAG application for fictional eCommerce support."""
from __future__ import annotations
import os
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .retrieval import load_docs, search_docs

ROOT = Path(__file__).resolve().parent.parent
app = FastAPI(title='OpsMind AI Knowledge Assistant',version='1.0.0',
    description='A read-only retrieval-augmented AI app with synthetic data, source citations, and an offline fallback.')
app.mount('/static',StaticFiles(directory=ROOT/'static'),name='static')

class AskRequest(BaseModel):
    question: str = Field(min_length=3,max_length=600)
    retrieval: Literal['auto','keyword','semantic'] = 'auto'

class Source(BaseModel):
    id: str
    title: str
    category: str
    excerpt: str

class AskResponse(BaseModel):
    question: str
    answer: str
    mode: Literal['no_match','reference_only','ai_generated']
    retrieval: Literal['keyword','semantic']
    sources: list[Source]
    warning: str|None=None

@app.get('/',include_in_schema=False)
def home()->FileResponse:
    return FileResponse(ROOT/'static'/'index.html')

@app.get('/api/health')
def health()->dict:
    return {'status':'ok','documents':len(load_docs()),
            'ai_enabled':bool(os.getenv('OPENAI_API_KEY')),
            'semantic_available':bool(os.getenv('OPENAI_API_KEY')),
            'read_only':True}

@app.get('/api/documents')
def documents()->list[dict]:
    return [{'id':d['id'],'title':d['title'],'category':d['category']} for d in load_docs()]

@app.post('/api/ask',response_model=AskResponse)
def ask(request:AskRequest)->AskResponse:
    question=request.question.strip()
    if len(question)<3:
        raise HTTPException(422,'Question must have at least three non-space characters')
    use_semantic=(request.retrieval=='semantic' or (request.retrieval=='auto' and bool(os.getenv('OPENAI_API_KEY'))))
    warning=None
    retrieval='keyword'
    if use_semantic:
        try:
            from .semantic import search_semantic
            docs=search_semantic(question)
            retrieval='semantic'
        except Exception:
            # Explicitly report fallback; never claim that semantic search ran.
            docs=search_docs(question)
            warning='Semantic search unavailable. Used keyword retrieval; check server settings.'
    else:
        docs=search_docs(question)
    sources=[Source(id=d['id'],title=d['title'],category=d['category'],excerpt=d['body']) for d in docs]
    if not docs:
        return AskResponse(question=question,answer='No sufficiently relevant document was found in the fictional knowledge base. Try ORD-1048, refund policy, shipping, or low stock.',mode='no_match',retrieval=retrieval,sources=[],warning=warning)
    if os.getenv('OPENAI_API_KEY'):
        try:
            from .llm import generate_answer
            answer=generate_answer(question,docs)
            return AskResponse(question=question,answer=answer,mode='ai_generated',retrieval=retrieval,sources=sources,warning=warning)
        except Exception:
            warning=(warning+' ' if warning else '')+'AI response unavailable. Displaying source records instead.'
    answer='Matching fictional records (not AI-generated):\n\n'+'\n\n'.join(f"[{d['id']}] {d['body']}" for d in docs[:2])
    return AskResponse(question=question,answer=answer,mode='reference_only',retrieval=retrieval,sources=sources,warning=warning)
