from app.agent.agent import SupportAgent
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
