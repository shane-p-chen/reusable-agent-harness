
from unittest.mock import Mock

import pytest
from pydantic import BaseModel, ConfigDict, ValidationError

from agent_core.registry import ToolRegistry
from agent_core.tools import Tool


class NavigationInput(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )

    url: str


class ClickInput(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )

    selector: str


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


@pytest.fixture
def click_tool() -> Tool:
    return Tool(
        name="click",
        description="Click a specified element.",
        input_model=ClickInput,
        handler=Mock(
            return_value={"clicked": True}
        ),
    )


@pytest.fixture
def registry() -> ToolRegistry:
    return ToolRegistry()


def test_empty_registry(registry):
    assert registry.list_tools() == []
    assert registry.get_schemas() == []


def test_register_tool(registry, navigation_tool):
    registry.register(navigation_tool)

    assert registry.get("navigate") is navigation_tool


def test_duplicate_registration(registry, navigation_tool):
    registry.register(navigation_tool)

    with pytest.raises(ValueError):
        registry.register(navigation_tool)


def test_get_unknown_tool(registry):
    with pytest.raises(KeyError):
        registry.get("unknown")


def test_list_tools(
    registry,
    navigation_tool,
    click_tool,
):
    registry.register(navigation_tool)
    registry.register(click_tool)

    assert registry.list_tools() == [
        navigation_tool,
        click_tool,
    ]


def test_get_schemas(
    registry,
    navigation_tool,
    click_tool,
):
    registry.register(navigation_tool)
    registry.register(click_tool)

    assert registry.get_schemas() == [
        navigation_tool.get_schema(),
        click_tool.get_schema(),
    ]


def test_execute_tool(
    registry,
    navigation_tool,
    click_tool,
):
    registry.register(navigation_tool)
    registry.register(click_tool)

    result = registry.execute(
        "navigate",
        {"url": "http://localhost:3000"},
    )

    assert result == {"status": "success"}

    navigation_tool.handler.assert_called_once_with(
        url="http://localhost:3000"
    )

    click_tool.handler.assert_not_called()


def test_execute_unknown_tool(registry):
    with pytest.raises(KeyError):
        registry.execute("unknown", {})


def test_invalid_arguments(registry, navigation_tool):
    registry.register(navigation_tool)

    with pytest.raises(ValidationError):
        registry.execute("navigate", {})

    navigation_tool.handler.assert_not_called()


def test_handler_failure(registry, navigation_tool):
    navigation_tool.handler.side_effect = RuntimeError(
        "Browser unavailable"
    )

    registry.register(navigation_tool)

    with pytest.raises(
        RuntimeError,
        match="Browser unavailable",
    ):
        registry.execute(
            "navigate",
            {"url": "http://localhost:3000"},
        )
