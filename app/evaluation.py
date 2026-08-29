"""Deterministic evaluation helpers for retrieval and tool selection."""

from dataclasses import dataclass
from time import perf_counter
from typing import Protocol

from app.models.schemas import AskResponse
from app.rag.store import RetrievedChunk


@dataclass(frozen=True)
class EvaluationCase:
    """A versioned question with expected, inspectable agent behaviour."""

    question: str
    expected_source: str | None = None
    expected_sources: list[str] | None = None
    expected_tool: str = "knowledge_base_search"
    expect_sources: bool = True
    expected_answer_terms: list[str] | None = None
    category: str = "general"


@dataclass(frozen=True)
class EvaluationResult:
    """One evaluation outcome, including response time for comparison."""

    case: EvaluationCase
    passed: bool
    tool_ok: bool
    sources_ok: bool
    answer_ok: bool
    elapsed_ms: float


class AnsweringAgent(Protocol):
    """Minimal agent contract used by the evaluation runner."""

    def answer(self, question: str) -> AskResponse: ...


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


def evaluate_agent_cases(
    agent: AnsweringAgent,
    cases: list[EvaluationCase],
) -> list[EvaluationResult]:
    """Check routing, expected sources, basic answer content, and latency."""

    results: list[EvaluationResult] = []
    for case in cases:
        started = perf_counter()
        response = agent.answer(case.question)
        elapsed_ms = (perf_counter() - started) * 1_000

        tool_ok = case.expected_tool in response.tools_used
        returned_sources = {citation.source for citation in response.citations}
        expected_sources = set(case.expected_sources or [])
        if case.expected_source:
            expected_sources.add(case.expected_source)
        if case.expect_sources:
            sources_ok = expected_sources.issubset(returned_sources)
        else:
            sources_ok = not returned_sources

        answer_terms = case.expected_answer_terms or []
        answer_ok = all(term.casefold() in response.answer.casefold() for term in answer_terms)

        results.append(
            EvaluationResult(
                case=case,
                passed=tool_ok and sources_ok and answer_ok,
                tool_ok=tool_ok,
                sources_ok=sources_ok,
                answer_ok=answer_ok,
                elapsed_ms=round(elapsed_ms, 1),
            )
        )
    return results
