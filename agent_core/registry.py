from typing import Any
from agent_core.tools import Tool

class ToolRegistry:
    """Manage tools available to an agent."""

    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        """Register a new tool."""

        if tool.name in self._tools:
            raise ValueError(
                f"Tool '{tool.name}' is already registered."
            )

        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool:
        """Retrieve a registered tool by name."""

        if name not in self._tools:
            raise KeyError(
                f"Tool '{name}' is not registered."
            )

        return self._tools[name]

    def list_tools(self) -> list[Tool]:
        """Return all registered tools."""

        return list(self._tools.values())

    def get_schemas(self) -> list[dict[str, Any]]:
        """Return schemas for all registed tools."""

        return [
            tool.get_schema()
            for tool in self._tools.values()
        ]

    def execute(
            self,
            name: str,
            arguments: dict[str, Any],
    ) -> Any:
        """Execute a registered tool by name."""

        tool = self.get(name)

        return tool.execute(arguments)