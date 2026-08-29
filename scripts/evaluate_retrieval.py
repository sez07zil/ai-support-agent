"""Index sample documents and evaluate retrieval, tools, and response time."""

import json
import sys
from pathlib import Path


# Allow the documented command `python scripts/evaluate_retrieval.py` to run
# from the project root without requiring a separate package installation.
PROJECT_DIRECTORY = Path(__file__).resolve().parents[1]
if str(PROJECT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIRECTORY))

from app.agent.agent import SupportAgent
from app.agent.llm import LLMConfigurationError
from app.core.config import PROJECT_ROOT, get_settings
from app.evaluation import EvaluationCase, evaluate_agent_cases, evaluate_hit_at_k
from app.rag.ingest import DocumentIngestor
from app.rag.store import ChromaStore
from app.tools.incident_lookup import LocalIncidentLookupTool
from app.tools.service_status import LocalServiceStatusTool


class OfflineEvaluationGenerator:
    """Prevent evaluation from making network calls or spending API credits."""

    def generate(self, *, question: str, context: str) -> str:
        raise LLMConfigurationError("Evaluation uses deterministic local fallbacks.")


def main() -> None:
    settings = get_settings()
    store = ChromaStore(
        path=settings.vector_db_path,
        collection_name=settings.rag_collection_name,
        min_score=settings.retrieval_min_score,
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
    retrieval_cases = [case for case in cases if case.expected_source]
    score = evaluate_hit_at_k(store, retrieval_cases, k=settings.retrieval_count)
    agent = SupportAgent(
        retriever=store,
        generator=OfflineEvaluationGenerator(),
        retrieval_count=settings.retrieval_count,
        service_status_tool=LocalServiceStatusTool(
            settings.mock_data_path / "service_status.json"
        ),
        incident_lookup_tool=LocalIncidentLookupTool(
            settings.mock_data_path / "incidents.json"
        ),
    )
    results = evaluate_agent_cases(agent, cases)

    print(f"Retrieval hit@{settings.retrieval_count}: {score:.0%} ({len(retrieval_cases)} known cases)")
    print("\nScenario evaluation:")
    for result in results:
        status = "PASS" if result.passed else "FAIL"
        print(
            f"- [{status}] {result.case.category}: {result.elapsed_ms:.1f} ms "
            f"(tool={result.tool_ok}, sources={result.sources_ok}, answer={result.answer_ok})"
        )

    passed = sum(result.passed for result in results)
    print(f"\nPassed: {passed}/{len(results)}")
    print(
        "Manual review remains required for answer quality and hallucinations "
        "when a live LLM is enabled."
    )


if __name__ == "__main__":
    main()
