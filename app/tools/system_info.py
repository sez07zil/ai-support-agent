"""A deliberately small local diagnostic tool."""

import platform
import sys


class SystemInformationTool:
    """Returns non-sensitive runtime information for basic support questions."""

    name = "system_information"

    def run(self) -> str:
        return (
            f"Operating system: {platform.system()} {platform.release()}\n"
            f"Python: {platform.python_version()}\n"
            f"Architecture: {platform.machine()}"
        )
