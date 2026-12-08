import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOLDEN_PATH = ROOT / "data" / "golden.jsonl"
CORPUS_DIR = ROOT / "data" / "corpus"

def load_golden(path=GOLDEN_PATH):
    with open(path, encoding="utf-8") as handle:
        rows = [json.loads(line) for line in handle if line.strip()]
    if len(rows) != 25:
        raise ValueError(f"Golden dataset must contain 25 questions; found {len(rows)}")
    return rows

def load_documents(corpus_dir=CORPUS_DIR):
    docs = []
    for path in sorted(Path(corpus_dir).glob("*")):
        if path.suffix.lower() == ".md":
            text = path.read_text(encoding="utf-8")
            # Keep page-labelled sections together as retrievable passages.
            chunks = [part.strip() for part in text.split("## ") if part.strip()]
            for idx, chunk in enumerate(chunks):
                docs.append({"source": path.name, "chunk_id": idx, "text": chunk})
        elif path.suffix.lower() == ".csv":
            docs.append({"source": path.name, "chunk_id": 0, "text": path.read_text(encoding="utf-8")})
    return docs
