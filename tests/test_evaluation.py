from app.evaluation import EvaluationCase, evaluate_hit_at_k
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
