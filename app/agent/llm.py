"""Optional OpenAI Responses API adapter."""

from openai import OpenAI, OpenAIError

from app.core.config import Settings


class LLMConfigurationError(RuntimeError):
    """Raised when generated answers are not explicitly configured."""


class LLMRequestError(RuntimeError):
    """Raised when the LLM provider cannot produce an answer safely."""


class OpenAIAnswerGenerator:
    """Creates grounded answers using the OpenAI Responses API.

    The API key is supplied explicitly from settings and is never logged or
    written to disk. This adapter is intentionally isolated so a different
    provider can replace it later without changing the agent or API routes.
    """

    def __init__(self, settings: Settings) -> None:
        self._api_key = settings.openai_api_key
        self._model = settings.openai_model
        self._enabled = settings.enable_llm

    def generate(self, *, question: str, context: str) -> str:
        """Generate an answer constrained to retrieved knowledge-base context."""

        if not self._enabled:
            raise LLMConfigurationError(
                "LLM generation is disabled. This response uses only local knowledge-base content."
            )
        if not self._api_key:
            raise LLMConfigurationError("OPENAI_API_KEY is not configured.")

        try:
            client = OpenAI(api_key=self._api_key)
            response = client.responses.create(
                model=self._model,
                instructions=(
                    "You are a careful IT support assistant. Answer in the same "
                    "language as the user. Use only the supplied knowledge-base "
                    "context. If the context is insufficient, say so clearly. "
                    "Cite supporting source labels such as [source:chunk] in your answer."
                ),
                input=f"Question:\n{question}\n\nKnowledge-base context:\n{context}",
            )
        except OpenAIError as error:
            # Do not surface provider exceptions: they can reveal operational
            # details and are not useful to an API consumer.
            raise LLMRequestError("The language model is currently unavailable.") from error

        answer = response.output_text.strip()
        if not answer:
            raise LLMRequestError("The language model returned an empty response.")
        return answer
