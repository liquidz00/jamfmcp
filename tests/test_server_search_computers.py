"""Tests for MCP server search tool behavior."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest


@pytest.mark.asyncio
async def test_search_computers_uses_lowercase_serial_filter_field() -> None:
    """Ensure the search tool uses Jamf's case-sensitive `hardware.serialNumber` field.

    Historically, using `hardware.SerialNumber` breaks filtering with:
    "A field is not in allowed filter fields".

    """

    from jamfmcp import server

    captured: dict[str, object] = {}

    async def fake_search_computers(
        *,
        filter_expression=None,
        page_size: int = 100,
        sections=None,
        ctx=None,
    ):
        captured["filter_expression"] = filter_expression
        captured["page_size"] = page_size
        return []

    server.mcp.jamf_api = SimpleNamespace()
    server.mcp.jamf_api.search_computers = AsyncMock(side_effect=fake_search_computers)

    # `@mcp.tool` wraps the function as a FunctionTool; use `.fn` to call the underlying coroutine.
    results = await server.search_computers.fn(identifier="ABC123", page_size="5")
    assert results == []

    filter_expression = captured["filter_expression"]
    assert filter_expression is not None

    field_names = [entry.name for entry in filter_expression.fields]
    assert "general.name" in field_names
    assert "hardware.serialNumber" in field_names
    assert "hardware.SerialNumber" not in field_names

    # Minimal regression guard: validation should not raise for the expected fields.
    filter_expression.validate(["general.name", "hardware.serialNumber"])

