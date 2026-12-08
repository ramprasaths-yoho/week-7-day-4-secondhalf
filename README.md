# Week 7 - Day 4 (Second Half): Golden Dataset + RAG Evaluation

A self-contained, offline RAG evaluation project based on the uploaded Week 7 Day 4 brief.

## What this project does
- Stores a 25-question golden set in `data/golden.jsonl`:
  - 12 simple factual questions
  - 6 multi-chunk questions
  - 4 table/CSV questions
  - 3 unanswerable questions
- Records each question's expected answer, source document, page, and difficulty.
- Loads Markdown and CSV source documents from `data/corpus/`.
- Runs a small local retrieval-and-answer pipeline for all questions.
- Saves answers, retrieved contexts, source documents, and scores to `results/evaluation_results.json`.
- Calculates source hit@5, a lightweight faithfulness proxy, and refusal accuracy.
- Produces a worst-five error table and labels each failure as retrieval or generation.
- Includes a quality gate that exits with an error if faithfulness is below 0.80.

> Note: RAGAS is an optional external evaluation framework. This project provides transparent offline proxy metrics so it runs without API keys. Install the optional `ragas` extra if you want to extend it with RAGAS in an LLM-backed environment. Do not describe the offline proxy as an official RAGAS score.

## Setup (Windows PowerShell)

```powershell
cd "C:\YOHO\TRAINING\Retrieval-Augmented Generation\week-7-day-4-secondhalf"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run the evaluation

```powershell
python -m src.run_eval
```

## Run tests

```powershell
python -m pytest -q
```

## Files to submit
- `data/golden.jsonl` — 25 reviewed-ready evaluation questions.
- `results/coverage_table.csv` — coverage by source type and difficulty.
- `results/evaluation_results.json` — all questions, answers, contexts, and sources.
- `results/worst_5_errors.csv` — five weakest questions and failure categories.

## Project structure

```text
week-7-day-4-secondhalf/
├── data/
│   ├── corpus/
│   │   ├── handbook.md
│   │   ├── policies.md
│   │   └── sales.csv
│   └── golden.jsonl
├── results/
├── src/
│   ├── __init__.py
│   ├── dataset.py
│   ├── pipeline.py
│   ├── evaluation.py
│   └── run_eval.py
├── tests/
│   └── test_project.py
├── requirements.txt
└── README.md
```

## Peer review
Ask a peer to review any 10 entries in `data/golden.jsonl` for clarity, answerability, and source/page correctness. Record the review outcome in your submission notes.
