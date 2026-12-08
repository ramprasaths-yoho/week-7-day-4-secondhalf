import csv
from pathlib import Path
from .pipeline import run_pipeline

def _normal(text):
    import re
    return re.sub(r"[^a-z0-9]+", " ", str(text).lower()).strip()

def run_eval(golden, documents, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    results = []
    hits = 0
    refusals_correct = 0
    refusal_total = 0
    faithfulness_values = []

    for item in golden:
        prediction = run_pipeline(item["question"], documents)
        expected_source = item["source_document"]
        source_hit = (not expected_source) or expected_source in prediction["sources"]
        hits += int(source_hit)
        unanswerable = item["question_type"] == "unanswerable"
        if unanswerable:
            refusal_total += 1
            refused = "not available" in prediction["answer"].lower()
            refusals_correct += int(refused)
            answer_correct = refused
        else:
            answer_correct = _normal(item["correct_answer"]) in _normal(prediction["answer"])
        # Transparent proxy: answer is supported when its expected source was retrieved
        # and the answer matches the reference (or correctly refuses).
        faithfulness = float(source_hit and answer_correct)
        faithfulness_values.append(faithfulness)
        failure_type = ""
        if not answer_correct:
            failure_type = "retrieval failure" if not source_hit else "generation failure"
        results.append({
            "id": item["id"], "question": item["question"],
            "expected_answer": item["correct_answer"], "answer": prediction["answer"],
            "contexts": prediction["contexts"], "sources": prediction["sources"],
            "expected_source": expected_source, "source_hit": source_hit,
            "answer_correct": answer_correct, "faithfulness_proxy": faithfulness,
            "failure_type": failure_type
        })

    count = len(golden)
    metrics = {
        "question_count": count,
        "source_hit_at_5": round(hits / count, 4),
        "faithfulness_proxy": round(sum(faithfulness_values) / count, 4),
        "refusal_accuracy": f"{refusals_correct}/{refusal_total}",
        "refusal_accuracy_rate": round(refusals_correct / refusal_total, 4) if refusal_total else 1.0,
        "note": "faithfulness_proxy is an offline heuristic, not an official RAGAS metric"
    }
    (output_dir / "evaluation_results.json").write_text(
        __import__("json").dumps({"metrics": metrics, "results": results}, indent=2),
        encoding="utf-8"
    )

    worst = sorted(results, key=lambda r: (r["answer_correct"], r["source_hit"]))[:5]
    with open(output_dir / "worst_5_errors.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["id","question","expected_answer","answer","failure_type","sources"])
        writer.writeheader()
        for row in worst:
            writer.writerow({"id": row["id"], "question": row["question"], "expected_answer": row["expected_answer"], "answer": row["answer"], "failure_type": row["failure_type"], "sources": ";".join(row["sources"])})

    coverage = {}
    for item in golden:
        key = (item["question_type"], item["difficulty"])
        coverage[key] = coverage.get(key, 0) + 1
    with open(output_dir / "coverage_table.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["question_type","difficulty","count"])
        for (kind, difficulty), total in sorted(coverage.items()):
            writer.writerow([kind, difficulty, total])

    return metrics, results
