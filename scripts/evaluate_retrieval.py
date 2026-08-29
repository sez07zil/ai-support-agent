"""Index local sample documents and report retrieval hit@k."""

import json
import sys
from pathlib import Path


# Allow the documented command `python scripts/evaluate_retrieval.py` to run
# from the project root without requiring a separate package installation.
PROJECT_DIRECTORY = Path(__file__).resolve().parents[1]
if str(PROJECT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIRECTORY))

from app.core.config import PROJECT_ROOT, get_settings
from app.evaluation import EvaluationCase, evaluate_hit_at_k
from app.rag.ingest import DocumentIngestor
from app.rag.store import ChromaStore


def main() -> None:
    settings = get_settings()
    store = ChromaStore(
        path=settings.vector_db_path,
        collection_name=settings.rag_collection_name,
    )
    ingestor = DocumentIngestor(
        store=store,
        documents_path=settings.documents_path,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    ingestor.reindex_saved_documents()

    cases_path = PROJECT_ROOT / "data" / "evaluation_cases.json"
    raw_cases = json.loads(cases_path.read_text(encoding="utf-8"))
    cases = [EvaluationCase(**case) for case in raw_cases]
    score = evaluate_hit_at_k(store, cases, k=settings.retrieval_count)
    print(f"Retrieval hit@{settings.retrieval_count}: {score:.0%} ({len(cases)} cases)")


if __name__ == "__main__":
    main()
