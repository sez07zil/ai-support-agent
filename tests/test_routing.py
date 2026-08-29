from app.agent.routing import ToolName, select_tool


def test_router_uses_knowledge_base_for_how_to_question() -> None:
    assert select_tool("How do I reconnect the VPN?") is ToolName.KNOWLEDGE_BASE_SEARCH


def test_router_selects_status_tool_for_availability_question() -> None:
    assert select_tool("Ist der VPN-Service verfügbar?") is ToolName.SERVICE_STATUS


def test_router_selects_incident_tool_before_status_tool() -> None:
    assert select_tool("What open service incidents are there?") is ToolName.INCIDENT_LOOKUP
