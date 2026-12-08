from pathlib import Path
from .dataset import load_documents, load_golden, ROOT
from .evaluation import run_eval

def main():
    golden = load_golden()
    documents = load_documents()
    metrics, results = run_eval(golden, documents, ROOT / "results")
    print("Golden set evaluation completed")
    print(f"Questions: {metrics['question_count']}")
    print(f"Source hit@5: {metrics['source_hit_at_5']}")
    print(f"Faithfulness proxy: {metrics['faithfulness_proxy']}")
    print(f"Refusal accuracy: {metrics['refusal_accuracy']}")
    print("Files saved in results/")
    if metrics["faithfulness_proxy"] < 0.80:
        raise SystemExit("QUALITY GATE FAILED: faithfulness proxy is below 0.80")

if __name__ == "__main__":
    main()
