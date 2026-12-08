from src.dataset import load_golden, load_documents
from src.pipeline import retrieve, run_pipeline
from src.evaluation import run_eval

def test_golden_set_has_required_distribution():
    rows = load_golden()
    counts = {}
    for row in rows:
        counts[row["question_type"]] = counts.get(row["question_type"], 0) + 1
    assert len(rows) == 25
    assert counts == {"simple_fact": 12, "multi_chunk": 6, "table_csv": 4, "unanswerable": 3}

def test_corpus_loads():
    docs = load_documents()
    assert {d["source"] for d in docs} == {"handbook.md", "policies.md", "sales.csv"}

def test_pipeline_returns_expected_structure():
    result = run_pipeline("What year was the portal launched?", load_documents())
    assert "answer" in result and "contexts" in result and "sources" in result

def test_evaluation_writes_artifacts(tmp_path):
    metrics, rows = run_eval(load_golden(), load_documents(), tmp_path)
    assert metrics["question_count"] == 25
    assert len(rows) == 25
    assert (tmp_path / "evaluation_results.json").exists()
    assert (tmp_path / "coverage_table.csv").exists()
    assert (tmp_path / "worst_5_errors.csv").exists()
