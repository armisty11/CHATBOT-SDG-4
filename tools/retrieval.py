"""Offline RAG over passages extracted from actual source educational PDFs."""
import json
import re
from functools import lru_cache
from pathlib import Path

KNOWLEDGE=Path(__file__).resolve().parents[1]/"knowledge"

@lru_cache(maxsize=1)
def records():
    topics=json.loads((KNOWLEDGE/"pdf_index.json").read_text(encoding="utf-8"))
    quizzes=json.loads((KNOWLEDGE/"practice_quizzes.json").read_text(encoding="utf-8"))
    for t in topics:
        t["quiz"]=quizzes.get(t["id"],[])
    return topics

STOP=set("a an the is are how can what why of in to for me my please explain about help with give example examples lesson lessons learn understand tell show topic quiz questions question make create practice study review test from and or do i you our this that it on ng ang mga ano paano sa ko naman paki simple terms".split())

def terms(text):
    return set(re.findall(r"[a-z0-9]+",text.lower()))-STOP

def rank(query):
    q=terms(query)
    scored=[]
    for item in records():
        title=terms(item["title"])
        aliases=set(item["keywords"])
        content=terms(" ".join(p["text"] for p in item["passages"]))
        # Avoid false-positive retrieval based on incidental prose alone.
        score=4*len(q&title)+3*len(q&aliases)+len(q&content)
        if score>=3 and (q&title or q&aliases or len(q&content)>=2):
            scored.append((score,item))
    return [item for score,item in sorted(scored,key=lambda s:-s[0])]

def search(query):
    found=rank(query)
    if not found:
        return {"status":"no_match","passages":[]}
    # Select the strongest matching topic. Passage slices are curated to contain
    # concept explanations; keep exact original-page provenance with every slice.
    topic=found[0]
    passages=[]
    chars=0
    for p in topic["passages"]:
        # Budget tool observation size and show citation metadata for each passage.
        item={k:p[k] for k in ("id","topic_id","title","document","publisher","original_pdf_page","bundled_pdf_page","file","source_url","license","text","attribution")}
        size=len(json.dumps(item,ensure_ascii=False))
        if chars+size>3650: break
        passages.append(item);chars+=size
    return {"status":"ok" if passages else "no_match","topic_id":topic["id"],"title":topic["title"],"passages":passages}
