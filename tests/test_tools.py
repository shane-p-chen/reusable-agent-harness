from unittest.mock import Mock
import pytest
from pydantic import BaseModel, ConfigDict, ValidationError

from agent_core.tools import Tool

class NavigationInput(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )

    url: str

@pytest.fixture
def navigation_tool() -> Tool:
    return Tool(
        name="navigate",
        description="Navigate to a specified URL.",
        input_model=NavigationInput,
        handler=Mock(
            return_value={"status": "success"}
        ),
    )

def test_tools_schema(navigation_tool):
    schema = navigation_tool.get_schema()

    assert schema["name"] == "navigate"
    assert schema["description"] == navigation_tool.description

    parameters = schema["parameters"]

    assert parameters["type"] == "object"
    assert parameters["properties"]["url"]["type"] == "string"
    assert "url" in parameters["required"]

def test_tool_execution(navigation_tool):
    result = navigation_tool.execute(
        {"url": "http://localhost:3000"}
    )

    assert result == {"status": "success"}

    navigation_tool.handler.assert_called_once_with(
        url="http://localhost:3000"
    )

@pytest.mark.parametrize(
    "arguments",
    [
        {},
        {"url": 123},
        {
            "url": "http://localhost:3000",
            "unexpected": True,
        },
    ],
)

def test_invalid_arguments(navigation_tool, arguments):
    with pytest.raises(ValidationError):
        navigation_tool.execute(arguments)

    navigation_tool.handler.assert_not_called()


def test_handler_failure(navigation_tool):
    navigation_tool.handler.side_effect = RuntimeError(
        "Browser unavailable"
    )

    with pytest.raises(
        RuntimeError,
        match="Browser unavailable",
    ):
        navigation_tool.execute(
            {"url": "http://localhost:3000"}
        )
