from app.evaluation import EvaluationCase, evaluate_agent_cases, evaluate_hit_at_k
from app.models.schemas import AskResponse, Citation
from app.rag.store import RetrievedChunk


class FakeStore:
    def search(self, question: str, *, limit: int) -> list[RetrievedChunk]:
        if "VPN" in question:
            return [RetrievedChunk("VPN guide", "vpn.md", 0, 0.9)]
        return [RetrievedChunk("Other guide", "other.md", 0, 0.8)]


def test_evaluate_hit_at_k_calculates_expected_score() -> None:
    cases = [
        EvaluationCase(question="VPN reset", expected_source="vpn.md"),
        EvaluationCase(question="Printer setup", expected_source="printer.md"),
    ]

    assert evaluate_hit_at_k(FakeStore(), cases, k=3) == 0.5


class FakeAgent:
    def answer(self, question: str) -> AskResponse:
        return AskResponse(
            answer="VPN is operational",
            citations=[Citation(source="vpn.md", chunk_index=0, score=0.9)],
            used_llm=False,
            tools_used=["knowledge_base_search"],
        )


def test_evaluate_agent_cases_checks_tool_sources_and_terms() -> None:
    case = EvaluationCase(
        question="VPN help",
        expected_source="vpn.md",
        expected_tool="knowledge_base_search",
        expected_answer_terms=["operational"],
    )

    result = evaluate_agent_cases(FakeAgent(), [case])[0]

    assert result.passed is True
    assert result.elapsed_ms >= 0
