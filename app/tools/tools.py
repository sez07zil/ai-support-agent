"""Compatibility module that exposes the agent's local tools."""

from app.tools.incident_lookup import LocalIncidentLookupTool
from app.tools.service_status import LocalServiceStatusTool
from app.tools.system_info import SystemInformationTool

__all__ = [
    "LocalIncidentLookupTool",
    "LocalServiceStatusTool",
    "SystemInformationTool",
]
