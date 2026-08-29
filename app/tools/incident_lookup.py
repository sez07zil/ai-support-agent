"""Local mock implementation of an incident-lookup tool."""

import json
from pathlib import Path
from typing import Any


class LocalIncidentLookupTool:
    """Read open incident test data without calling an external system."""

    name = "incident_lookup"

    def __init__(self, data_path: Path) -> None:
        self._data_path = data_path

    def run(self, question: str) -> str:
        """Return open incidents, optionally filtered to a service mentioned in a question."""

        incidents = self._load_incidents()
        open_incidents = [
            incident for incident in incidents if str(incident["status"]).casefold() == "open"
        ]
        matches = [
            incident
            for incident in open_incidents
            if str(incident["service"]).casefold() in question.casefold()
        ]
        selected = matches or open_incidents

        if not selected:
            return "No open incidents in the local mock data."

        return "\n".join(
            [
                "Open incidents (local mock data — not a live production system):",
                *[self._format_incident(incident) for incident in selected],
            ]
        )

    @staticmethod
    def _format_incident(incident: dict[str, Any]) -> str:
        return (
            f"- {incident['id']} | {incident['service']} | "
            f"{incident['severity']}: {incident['summary']}"
        )

    def _load_incidents(self) -> list[dict[str, Any]]:
        try:
            payload = json.loads(self._data_path.read_text(encoding="utf-8"))
            incidents = payload["incidents"]
        except (OSError, KeyError, json.JSONDecodeError, TypeError) as error:
            raise RuntimeError("Local incident test data is unavailable.") from error

        if not isinstance(incidents, list):
            raise RuntimeError("Local incident test data is invalid.")
        return incidents
