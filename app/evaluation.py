"""Small, deterministic retrieval-evaluation helpers."""

from dataclasses import dataclass
from typing import Protocol

from app.rag.store import RetrievedChunk


@dataclass(frozen=True)
class EvaluationCase:
    """A question with a source that retrieval should find."""

    question: str
    expected_source: str


class SearchableStore(Protocol):
    def search(self, question: str, *, limit: int) -> list[RetrievedChunk]: ...


def evaluate_hit_at_k(
    store: SearchableStore,
    cases: list[EvaluationCase],
    *,
    k: int,
) -> float:
    """Return the fraction of cases whose expected source appears in top-k."""

    if not cases:
        raise ValueError("At least one evaluation case is required.")

    hits = 0
    for case in cases:
        results = store.search(case.question, limit=k)
        if any(result.source == case.expected_source for result in results):
            hits += 1
    return hits / len(cases)
