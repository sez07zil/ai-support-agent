"""The application's small, inspectable support-agent workflow."""

from typing import Protocol

from app.agent.llm import LLMConfigurationError, LLMRequestError
from app.agent.routing import ToolName, select_tool
from app.models.schemas import AskResponse, Citation
from app.rag.store import RetrievedChunk
from app.tools.incident_lookup import LocalIncidentLookupTool
from app.tools.service_status import LocalServiceStatusTool
from app.tools.system_info import SystemInformationTool


class Retriever(Protocol):
    """The retrieval capability required by the agent."""

    def search(self, question: str, *, limit: int) -> list[RetrievedChunk]: ...


class AnswerGenerator(Protocol):
    """The optional generated-answer capability required by the agent."""

    def generate(self, *, question: str, context: str) -> str: ...


class SupportAgent:
    """Coordinates retrieval, local tools, and optional text generation.

    This is an agent in the practical sense: it selects a capability for the
    request, gathers evidence, and returns a transparent result. Tool selection
    is deliberately rule-based for this portfolio version, so it stays easy to
    inspect and test without an LLM or external service.
    """

    def __init__(
        self,
        *,
        retriever: Retriever,
        generator: AnswerGenerator,
        retrieval_count: int,
        system_info_tool: SystemInformationTool | None = None,
        service_status_tool: LocalServiceStatusTool | None = None,
        incident_lookup_tool: LocalIncidentLookupTool | None = None,
    ) -> None:
        self._retriever = retriever
        self._generator = generator
        self._retrieval_count = retrieval_count
        self._system_info_tool = system_info_tool or SystemInformationTool()
        self._service_status_tool = service_status_tool
        self._incident_lookup_tool = incident_lookup_tool

    def answer(self, question: str) -> AskResponse:
        """Answer a question with a tool result or retrieved source material."""

        selected_tool = select_tool(question)

        if selected_tool is ToolName.SYSTEM_INFORMATION:
            return AskResponse(
                answer=self._system_info_tool.run(),
                used_llm=False,
                tools_used=[self._system_info_tool.name],
            )

        if selected_tool is ToolName.SERVICE_STATUS:
            if self._service_status_tool is None:
                raise RuntimeError("The service-status tool is not configured.")
            return AskResponse(
                answer=self._service_status_tool.run(question),
                used_llm=False,
                tools_used=[self._service_status_tool.name],
                warning="This response uses local mock data, not a live production system.",
            )

        if selected_tool is ToolName.INCIDENT_LOOKUP:
            if self._incident_lookup_tool is None:
                raise RuntimeError("The incident-lookup tool is not configured.")
            return AskResponse(
                answer=self._incident_lookup_tool.run(question),
                used_llm=False,
                tools_used=[self._incident_lookup_tool.name],
                warning="This response uses local mock data, not a live production system.",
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
        excerpt = matches[0].content.lstrip("#").lstrip()
        try:
            generated_answer = self._generator.generate(question=question, context=context)
        except LLMConfigurationError as error:
            return AskResponse(
                answer=(
                    "Generated answers are disabled, so here is the most relevant "
                    f"knowledge-base excerpt:\n\n{excerpt}"
                ),
                citations=citations,
                used_llm=False,
                tools_used=["knowledge_base_search"],
                warning=str(error),
            )
        except LLMRequestError:
            return AskResponse(
                answer=(
                    "The language model is temporarily unavailable, so here is the "
                    f"most relevant knowledge-base excerpt:\n\n{excerpt}"
                ),
                citations=citations,
                used_llm=False,
                tools_used=["knowledge_base_search"],
                warning="The generated-answer service is temporarily unavailable.",
            )

        return AskResponse(
            answer=generated_answer,
            citations=citations,
            used_llm=True,
            tools_used=["knowledge_base_search", "openai_responses"],
        )
