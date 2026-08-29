"""Small, explainable intent routing for the support-agent tools."""

from enum import StrEnum


class ToolName(StrEnum):
    """Capabilities the agent can select for a user question."""

    KNOWLEDGE_BASE_SEARCH = "knowledge_base_search"
    SERVICE_STATUS = "service_status"
    INCIDENT_LOOKUP = "incident_lookup"
    SYSTEM_INFORMATION = "system_information"


def select_tool(question: str) -> ToolName:
    """Choose one tool using transparent keyword rules.

    A rule-based router is deliberate for this portfolio version: every routing
    decision is predictable, requires no external model call, and is easy to
    extend or replace with an LLM router later.
    """

    normalized = question.casefold()

    if _contains_any(
        normalized,
        ("incident", "incidents", "störung", "störungen", "ausfallmeldung"),
    ):
        return ToolName.INCIDENT_LOOKUP

    if _contains_any(
        normalized,
        (
            "system info",
            "system information",
            "systeminfo",
            "operating system",
            "betriebssystem",
            "python version",
            "python-version",
        ),
    ):
        return ToolName.SYSTEM_INFORMATION

    if _contains_any(
        normalized,
        (
            "service status",
            "status",
            "available",
            "availability",
            "verfügbar",
            "verfügbarkeit",
            "läuft",
            "outage",
            "dienst ausgefallen",
        ),
    ):
        return ToolName.SERVICE_STATUS

    return ToolName.KNOWLEDGE_BASE_SEARCH


def _contains_any(text: str, keywords: tuple[str, ...]) -> bool:
    return any(keyword in text for keyword in keywords)
