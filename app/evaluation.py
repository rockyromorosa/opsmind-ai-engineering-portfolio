"""Reproducible offline retrieval benchmark using synthetic examples."""
from __future__ import annotations
import json
from pathlib import Path
from .retrieval import search_docs

DATA=Path(__file__).resolve().parent.parent/'data'/'eval_cases.json'

def evaluate()->dict:
    cases=json.loads(DATA.read_text(encoding='utf-8'))
    good_top1=good_top3=0
    results=[]
    for case in cases:
        records=search_docs(case['question'])
        ids=[d['id'] for d in records]
        expected=case['expected_id']
        top1=ids[0]==expected if expected else len(ids)==0
        top3=expected in ids if expected else len(ids)==0
        good_top1+=int(top1);good_top3+=int(top3)
        results.append({'question':case['question'],'expected':expected,'returned':ids,'top1_pass':top1,'top3_pass':top3})
    return {'dataset':'synthetic offline retrieval','cases':len(cases),'top1_accuracy':round(good_top1/len(cases),3),'top3_recall':round(good_top3/len(cases),3),'results':results}

if __name__=='__main__':
    print(json.dumps(evaluate(),indent=2))
