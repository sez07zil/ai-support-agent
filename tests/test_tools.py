import json

from app.tools.incident_lookup import LocalIncidentLookupTool
from app.tools.service_status import LocalServiceStatusTool


def test_service_status_tool_returns_named_service(tmp_path) -> None:
    path = tmp_path / "service_status.json"
    path.write_text(
        json.dumps(
            {
                "services": [
                    {"name": "VPN", "status": "operational", "message": "Available."}
                ]
            }
        ),
        encoding="utf-8",
    )
    tool = LocalServiceStatusTool(path)

    result = tool.run("Is the VPN service available?")

    assert "VPN: operational" in result
    assert "local mock data" in result


def test_incident_lookup_filters_a_named_service(tmp_path) -> None:
    path = tmp_path / "incidents.json"
    path.write_text(
        json.dumps(
            {
                "incidents": [
                    {
                        "id": "INC-1",
                        "service": "Email",
                        "status": "open",
                        "severity": "medium",
                        "summary": "Delayed sync.",
                    },
                    {
                        "id": "INC-2",
                        "service": "VPN",
                        "status": "open",
                        "severity": "low",
                        "summary": "Connection issue.",
                    },
                ]
            }
        ),
        encoding="utf-8",
    )
    tool = LocalIncidentLookupTool(path)

    result = tool.run("Which open incidents affect Email?")

    assert "INC-1" in result
    assert "INC-2" not in result
