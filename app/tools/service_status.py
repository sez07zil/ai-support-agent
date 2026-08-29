"""Local mock implementation of a service-status tool."""

import json
from pathlib import Path
from typing import Any


class LocalServiceStatusTool:
    """Read realistic, non-sensitive service status test data from JSON."""

    name = "service_status"

    def __init__(self, data_path: Path) -> None:
        self._data_path = data_path

    def run(self, question: str) -> str:
        """Return the requested service status, or a compact status overview."""

        payload = self._load_payload()
        services = payload["services"]
        matches = [
            service
            for service in services
            if str(service["name"]).casefold() in question.casefold()
        ]

        if matches:
            lines = [self._format_service(service) for service in matches]
            return "\n".join(
                [
                    "Service status (local mock data — not a live production system):",
                    *lines,
                ]
            )

        lines = [self._format_service(service) for service in services]
        return "\n".join(
            [
                "Service status overview (local mock data — not a live production system):",
                *lines,
                "Ask for a named service such as VPN, Email, or Identity & Access.",
            ]
        )

    @staticmethod
    def _format_service(service: dict[str, Any]) -> str:
        return f"- {service['name']}: {service['status']} — {service['message']}"

    def _load_payload(self) -> dict[str, list[dict[str, Any]]]:
        try:
            payload = json.loads(self._data_path.read_text(encoding="utf-8"))
            services = payload["services"]
        except (OSError, KeyError, json.JSONDecodeError, TypeError) as error:
            raise RuntimeError("Local service-status test data is unavailable.") from error

        if not isinstance(services, list):
            raise RuntimeError("Local service-status test data is invalid.")
        return {"services": services}
