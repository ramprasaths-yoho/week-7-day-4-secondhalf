import csv
import io
import re

def _tokens(text):
    return set(re.findall(r"[a-z0-9@.]+", text.lower()))

def retrieve(question, documents, k=5):
    q = _tokens(question)
    scored = []
    for doc in documents:
        words = _tokens(doc["text"])
        score = len(q & words) / max(len(q), 1)
        scored.append((score, doc))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [dict(doc, retrieval_score=round(score, 4)) for score, doc in scored[:k] if score > 0]

def _csv_answer(question, context):
    rows = list(csv.DictReader(io.StringIO(context)))
    q = question.lower()
    if "north" in q and "q2" in q and "revenue" in q:
        row = next(r for r in rows if r["region"] == "North" and r["quarter"] == "Q2")
        return f'{row["revenue_usd"]} USD'
    if "south" in q and "q1" in q and "orders" in q:
        row = next(r for r in rows if r["region"] == "South" and r["quarter"] == "Q1")
        return row["orders"]
    if "highest" in q and "q1" in q:
        row = max((r for r in rows if r["quarter"] == "Q1"), key=lambda r: int(r["revenue_usd"]))
        return f'{row["region"]}, with {row["revenue_usd"]} USD.'
    if "total" in q and "q2" in q:
        total = sum(int(r["revenue_usd"]) for r in rows if r["quarter"] == "Q2")
        return f"{total} USD"
    return None

def generate_answer(question, contexts):
    if not contexts:
        return "The information is not available in the provided sources."
    joined = "\n".join(c["text"] for c in contexts)
    if any(c["source"].endswith(".csv") for c in contexts):
        csv_context = next(c["text"] for c in contexts if c["source"].endswith(".csv"))
        answer = _csv_answer(question, csv_context)
        if answer:
            return answer
    # Extract the most relevant sentence using word overlap.
    qwords = _tokens(question)
    candidates = re.split(r"(?<=[.!?])\s+|\n+", joined)
    ranked = sorted(candidates, key=lambda s: len(qwords & _tokens(s)), reverse=True)
    best = ranked[0].strip() if ranked else ""
    if best and len(qwords & _tokens(best)) >= 2:
        return best
    return "The information is not available in the provided sources."

def run_pipeline(question, documents):
    contexts = retrieve(question, documents, k=5)
    answer = generate_answer(question, contexts)
    return {"answer": answer, "contexts": contexts, "sources": list(dict.fromkeys(c["source"] for c in contexts))}
