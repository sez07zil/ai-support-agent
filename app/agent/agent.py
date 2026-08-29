"""The application's small, inspectable support-agent workflow."""

from typing import Protocol

from app.agent.llm import LLMConfigurationError, OpenAIAnswerGenerator
from app.models.schemas import AskResponse, Citation
from app.rag.store import RetrievedChunk
from app.tools.system_info import SystemInformationTool


class Retriever(Protocol):
    """The retrieval capability required by the agent."""

    def search(self, question: str, *, limit: int) -> list[RetrievedChunk]: ...


class SupportAgent:
    """Coordinates retrieval, one safe tool, and optional text generation.

    This is an agent in the practical sense: it selects a capability for the
    request, gathers evidence, and returns a transparent result. Its simple
    control flow makes it easy to test and later extend with API tools.
    """

    def __init__(
        self,
        *,
        retriever: Retriever,
        generator: OpenAIAnswerGenerator,
        retrieval_count: int,
        system_info_tool: SystemInformationTool | None = None,
    ) -> None:
        self._retriever = retriever
        self._generator = generator
        self._retrieval_count = retrieval_count
        self._system_info_tool = system_info_tool or SystemInformationTool()

    def answer(self, question: str) -> AskResponse:
        """Answer a question with a tool result or retrieved source material."""

        if self._is_system_question(question):
            return AskResponse(
                answer=self._system_info_tool.run(),
                used_llm=False,
                tools_used=[self._system_info_tool.name],
            )

        matches = self._retriever.search(question, limit=self._retrieval_count)
        citations = [
            Citation(
                source=match.source,
                chunk_index=match.chunk_index,
                score=match.score,
            )
            for match in matches
        ]
        if not matches:
            return AskResponse(
                answer=(
                    "I could not find relevant information in the local knowledge base. "
                    "Upload a .md or .txt support document and try again."
                ),
                citations=[],
                used_llm=False,
                tools_used=["knowledge_base_search"],
            )

        context = "\n\n".join(
            f"[{match.source}:{match.chunk_index}]\n{match.content}" for match in matches
        )
        try:
            generated_answer = self._generator.generate(question=question, context=context)
        except LLMConfigurationError:
            return AskResponse(
                answer=(
                    "A language model is not configured, so here is the most relevant "
                    f"knowledge-base excerpt:\n\n{matches[0].content}"
                ),
                citations=citations,
                used_llm=False,
                tools_used=["knowledge_base_search"],
                warning="Set OPENAI_API_KEY in .env to enable generated answers.",
            )

        return AskResponse(
            answer=generated_answer,
            citations=citations,
            used_llm=True,
            tools_used=["knowledge_base_search", "openai_responses"],
        )

    @staticmethod
    def _is_system_question(question: str) -> bool:
        normalized = question.casefold()
        keywords = (
            "system info",
            "system information",
            "systeminfo",
            "operating system",
            "betriebssystem",
            "python version",
            "python-version",
        )
        return any(keyword in normalized for keyword in keywords)
