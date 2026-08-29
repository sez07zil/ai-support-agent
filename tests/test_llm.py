import pytest

from app.agent.llm import LLMConfigurationError, OpenAIAnswerGenerator
from app.core.config import Settings


def test_disabled_llm_never_attempts_an_external_request() -> None:
    generator = OpenAIAnswerGenerator(
        Settings(openai_api_key="test-only-value", enable_llm=False)
    )

    with pytest.raises(LLMConfigurationError, match="disabled"):
        generator.generate(question="How do I reconnect?", context="VPN guide")
