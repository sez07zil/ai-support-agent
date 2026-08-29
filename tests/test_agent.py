from app.agent.agent import SupportAgent
from app.agent.llm import LLMRequestError
from app.rag.store import RetrievedChunk


class FakeRetriever:
    def search(self, question: str, *, limit: int) -> list[RetrievedChunk]:
        return [
            RetrievedChunk(
                content="Reset the VPN by disconnecting and reconnecting.",
                source="vpn-guide.md",
                chunk_index=2,
                score=0.92,
            )
        ]


class FakeGenerator:
    def generate(self, *, question: str, context: str) -> str:
        assert question == "How do I reset the VPN?"
        assert "vpn-guide.md:2" in context
        return "Disconnect and reconnect the VPN. [vpn-guide.md:2]"


class UnavailableGenerator:
    def generate(self, *, question: str, context: str) -> str:
        raise LLMRequestError("Provider unavailable")


class FakeServiceStatusTool:
    name = "service_status"

    def run(self, question: str) -> str:
        assert "VPN" in question
        return "VPN: operational"


class FakeIncidentLookupTool:
    name = "incident_lookup"

    def run(self, question: str) -> str:
        assert "incidents" in question
        return "INC-DEMO-1042 | Email"


def test_agent_returns_generated_answer_with_citation() -> None:
    agent = SupportAgent(
        retriever=FakeRetriever(),  # type: ignore[arg-type]
        generator=FakeGenerator(),  # type: ignore[arg-type]
        retrieval_count=4,
    )

    result = agent.answer("How do I reset the VPN?")

    assert result.used_llm is True
    assert result.citations[0].source == "vpn-guide.md"
    assert "knowledge_base_search" in result.tools_used


def test_agent_uses_safe_system_tool_without_llm() -> None:
    agent = SupportAgent(
        retriever=FakeRetriever(),  # type: ignore[arg-type]
        generator=FakeGenerator(),  # type: ignore[arg-type]
        retrieval_count=4,
    )

    result = agent.answer("What Python version is this system using?")

    assert result.used_llm is False
    assert result.tools_used == ["system_information"]
    assert "Python:" in result.answer


def test_agent_falls_back_to_sources_when_llm_is_unavailable() -> None:
    agent = SupportAgent(
        retriever=FakeRetriever(),  # type: ignore[arg-type]
        generator=UnavailableGenerator(),  # type: ignore[arg-type]
        retrieval_count=4,
    )

    result = agent.answer("How do I reset the VPN?")

    assert result.used_llm is False
    assert result.citations[0].source == "vpn-guide.md"
    assert result.warning == "The generated-answer service is temporarily unavailable."


def test_agent_routes_service_status_question_to_status_tool() -> None:
    agent = SupportAgent(
        retriever=FakeRetriever(),  # type: ignore[arg-type]
        generator=FakeGenerator(),  # type: ignore[arg-type]
        retrieval_count=4,
        service_status_tool=FakeServiceStatusTool(),  # type: ignore[arg-type]
    )

    result = agent.answer("Is the VPN service available?")

    assert result.answer == "VPN: operational"
    assert result.used_llm is False
    assert result.citations == []
    assert result.tools_used == ["service_status"]


def test_agent_routes_incident_question_to_incident_tool() -> None:
    agent = SupportAgent(
        retriever=FakeRetriever(),  # type: ignore[arg-type]
        generator=FakeGenerator(),  # type: ignore[arg-type]
        retrieval_count=4,
        incident_lookup_tool=FakeIncidentLookupTool(),  # type: ignore[arg-type]
    )

    result = agent.answer("Which open incidents are there?")

    assert result.answer == "INC-DEMO-1042 | Email"
    assert result.used_llm is False
    assert result.citations == []
    assert result.tools_used == ["incident_lookup"]
