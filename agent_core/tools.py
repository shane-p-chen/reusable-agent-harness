from dataclasses import dataclass
from typing import Any, Callable
from pydantic import BaseModel

@dataclass(frozen=True)
class Tool:
    """Definition of an executable agent tool."""

    name: str
    description: str
    input_model: type[BaseModel]
    handler: Callable[..., Any]

    def get_schema(self) -> dict[str, Any]:
        """Return the tool's provider-independent schema."""

        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.input_model.model_json_schema(),
        }

    def execute(self, arguments: dict[str, Any]) -> Any:
        """Validate arguments and execute the tool."""

        validated = self.input_model.model_validate(arguments)

        return self.handler(**validated.model_dump())