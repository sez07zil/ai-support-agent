"""Optional OpenAI Responses API adapter."""

from openai import OpenAI

from app.core.config import Settings


class LLMConfigurationError(RuntimeError):
    """Raised when a generative answer was requested without an API key."""


class OpenAIAnswerGenerator:
    """Creates grounded answers using the OpenAI Responses API.

    The API key is supplied explicitly from settings and is never logged or
    written to disk. This adapter is intentionally isolated so a different
    provider can replace it later without changing the agent or API routes.
    """

    def __init__(self, settings: Settings) -> None:
        self._api_key = settings.openai_api_key
        self._model = settings.openai_model

    def generate(self, *, question: str, context: str) -> str:
        """Generate an answer constrained to retrieved knowledge-base context."""

        if not self._api_key:
            raise LLMConfigurationError("OPENAI_API_KEY is not configured.")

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
        answer = response.output_text.strip()
        if not answer:
            raise RuntimeError("The language model returned an empty response.")
        return answer
