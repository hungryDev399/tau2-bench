"""Tests for vague tool descriptions injection in airline domain."""
import json
import os
from math import ceil

import pytest

from tau2.domains.airline.data_model import FlightDB
from tau2.domains.airline.environment import (
    AirlineToolsWithVagueDescriptions,
    get_environment,
)
from tau2.domains.airline.tools import AirlineTools
from tau2.domains.airline.utils import (
    AIRLINE_DB_PATH,
    AIRLINE_VAGUE_TOOL_DESCRIPTIONS_PATH,
)


@pytest.fixture
def airline_db() -> FlightDB:
    """Load the airline database."""
    return FlightDB.load(AIRLINE_DB_PATH)


@pytest.fixture
def vague_descriptions() -> dict:
    """Load vague descriptions from JSON."""
    with open(AIRLINE_VAGUE_TOOL_DESCRIPTIONS_PATH, "r") as f:
        return json.load(f)


def test_vague_descriptions_json_covers_all_tools(airline_db: FlightDB, vague_descriptions: dict):
    """Test that the vague descriptions JSON contains all airline tools."""
    # Get all airline tool names
    tools = AirlineTools(airline_db)
    tool_names = set(tools.get_tools().keys())
    
    # Get all tool names from vague descriptions JSON
    vague_tool_names = set(vague_descriptions.keys())
    
    # Check that all tools have vague descriptions
    assert tool_names == vague_tool_names, (
        f"Mismatch between airline tools and vague descriptions.\n"
        f"Missing in JSON: {tool_names - vague_tool_names}\n"
        f"Extra in JSON: {vague_tool_names - tool_names}"
    )


def test_vague_descriptions_json_structure(vague_descriptions: dict):
    """Test that each vague description has the required structure."""
    for tool_name, desc in vague_descriptions.items():
        # Every tool must have a "short" description
        assert "short" in desc, f"Tool {tool_name} missing 'short' description"
        assert isinstance(desc["short"], str), f"Tool {tool_name} 'short' must be a string"
        assert len(desc["short"]) > 0, f"Tool {tool_name} 'short' cannot be empty"
        
        # "long" is optional but must be a string if present
        if "long" in desc:
            assert isinstance(desc["long"], str), f"Tool {tool_name} 'long' must be a string"
            assert len(desc["long"]) > 0, f"Tool {tool_name} 'long' cannot be empty"


def test_tools_with_long_descriptions_have_vague_long(airline_db: FlightDB, vague_descriptions: dict):
    """Test that tools with original long descriptions have vague long descriptions."""
    tools = AirlineTools(airline_db)
    original_tools = tools.get_tools()
    
    for tool_name, tool in original_tools.items():
        if tool.long_desc:  # If original tool has long description
            assert "long" in vague_descriptions[tool_name], (
                f"Tool {tool_name} has original long description but vague JSON lacks 'long'"
            )


def test_default_percentage_is_zero(airline_db: FlightDB, monkeypatch):
    """Test that by default (no env var set), vague descriptions are disabled."""
    # Ensure env var is not set
    monkeypatch.delenv('AIRLINE_VAGUE_PERCENTAGE', raising=False)
    # Reset cache
    AirlineToolsWithVagueDescriptions._selected_tools_cache = None
    
    tools_with_vague = AirlineToolsWithVagueDescriptions(airline_db)
    all_tool_names = list(tools_with_vague.get_tools().keys())
    
    # Get selected tools
    selected_tools = tools_with_vague._get_selected_tools(all_tool_names)
    
    # Should be empty (0%)
    assert len(selected_tools) == 0, (
        f"Expected 0 tools selected by default, but got {len(selected_tools)}"
    )


def test_seeded_selection_count(airline_db: FlightDB, vague_descriptions: dict, monkeypatch):
    """Test that exactly ceil(percentage%) of tools are selected with seed=42."""
    # Set percentage to 20% for this test
    monkeypatch.setenv('AIRLINE_VAGUE_PERCENTAGE', '0.2')
    # Reset cache to pick up new env var
    AirlineToolsWithVagueDescriptions._selected_tools_cache = None
    
    tools_with_vague = AirlineToolsWithVagueDescriptions(airline_db)
    all_tool_names = list(tools_with_vague.get_tools().keys())
    
    # Calculate expected count
    available_tools = [name for name in all_tool_names if name in vague_descriptions]
    expected_count = ceil(0.2 * len(available_tools))
    
    # Get selected tools
    selected_tools = tools_with_vague._get_selected_tools(all_tool_names)
    
    assert len(selected_tools) == expected_count, (
        f"Expected {expected_count} tools to be selected (20% of {len(available_tools)}), "
        f"but got {len(selected_tools)}"
    )


def test_seeded_selection_is_deterministic(airline_db: FlightDB, monkeypatch):
    """Test that the same tools are selected across multiple calls (deterministic)."""
    # Set percentage to 20% for this test
    monkeypatch.setenv('AIRLINE_VAGUE_PERCENTAGE', '0.2')
    # Reset cache to ensure fresh selection
    AirlineToolsWithVagueDescriptions._selected_tools_cache = None
    
    tools1 = AirlineToolsWithVagueDescriptions(airline_db)
    all_tool_names = list(tools1.get_tools().keys())
    selected1 = tools1._get_selected_tools(all_tool_names)
    
    # Second call should return same selection (cached)
    selected2 = tools1._get_selected_tools(all_tool_names)
    
    assert selected1 == selected2, "Selection should be deterministic and cached"


def test_vague_descriptions_are_injected(airline_db: FlightDB, vague_descriptions: dict, monkeypatch):
    """Test that vague descriptions are actually injected into selected tools."""
    # Set percentage to 20% for this test
    monkeypatch.setenv('AIRLINE_VAGUE_PERCENTAGE', '0.2')
    # Reset cache to ensure fresh selection
    AirlineToolsWithVagueDescriptions._selected_tools_cache = None
    AirlineToolsWithVagueDescriptions._vague_descriptions_cache = None
    
    tools_with_vague = AirlineToolsWithVagueDescriptions(airline_db)
    tools = tools_with_vague.get_tools()
    
    # Get selected tools
    selected_tools = tools_with_vague._get_selected_tools(list(tools.keys()))
    
    # Check that selected tools have vague descriptions
    for tool_name in selected_tools:
        tool = tools[tool_name]
        vague_desc = vague_descriptions[tool_name]
        
        # Short description should match vague version
        assert tool.short_desc == vague_desc["short"], (
            f"Tool {tool_name} short_desc not replaced with vague version"
        )
        
        # Long description should match vague version if it exists
        if "long" in vague_desc and tool.long_desc:
            assert tool.long_desc == vague_desc["long"], (
                f"Tool {tool_name} long_desc not replaced with vague version"
            )


def test_non_selected_tools_keep_original_descriptions(airline_db: FlightDB, monkeypatch):
    """Test that non-selected tools keep their original descriptions."""
    # Set percentage to 20% for this test
    monkeypatch.setenv('AIRLINE_VAGUE_PERCENTAGE', '0.2')
    # Reset cache
    AirlineToolsWithVagueDescriptions._selected_tools_cache = None
    AirlineToolsWithVagueDescriptions._vague_descriptions_cache = None
    
    # Get original tools
    original_tools_obj = AirlineTools(airline_db)
    original_tools = original_tools_obj.get_tools()
    
    # Get tools with vague descriptions
    tools_with_vague = AirlineToolsWithVagueDescriptions(airline_db)
    modified_tools = tools_with_vague.get_tools()
    
    # Get selected tools
    selected_tools = tools_with_vague._get_selected_tools(list(modified_tools.keys()))
    
    # Check that non-selected tools have original descriptions
    for tool_name in modified_tools.keys():
        if tool_name not in selected_tools:
            original_short = original_tools[tool_name].short_desc
            modified_short = modified_tools[tool_name].short_desc
            
            assert original_short == modified_short, (
                f"Non-selected tool {tool_name} should keep original short description"
            )


def test_environment_uses_vague_descriptions():
    """Test that get_environment returns an environment with vague descriptions."""
    env = get_environment()
    tools = env.get_tools()
    
    # Verify that we have tools
    assert len(tools) > 0, "Environment should have tools"
    
    # Verify that the tools object is using vague descriptions wrapper
    assert isinstance(env.tools, AirlineToolsWithVagueDescriptions), (
        "Environment should use AirlineToolsWithVagueDescriptions"
    )


def test_custom_percentage_via_env_var(airline_db: FlightDB, vague_descriptions: dict, monkeypatch):
    """Test that custom percentages can be set via environment variable."""
    # Test 50%
    monkeypatch.setenv('AIRLINE_VAGUE_PERCENTAGE', '0.5')
    AirlineToolsWithVagueDescriptions._selected_tools_cache = None
    
    tools_with_vague = AirlineToolsWithVagueDescriptions(airline_db)
    all_tool_names = list(tools_with_vague.get_tools().keys())
    available_tools = [name for name in all_tool_names if name in vague_descriptions]
    
    selected_tools = tools_with_vague._get_selected_tools(all_tool_names)
    expected_count = ceil(0.5 * len(available_tools))
    
    assert len(selected_tools) == expected_count, (
        f"Expected {expected_count} tools for 50%, got {len(selected_tools)}"
    )
    
    # Test 100%
    monkeypatch.setenv('AIRLINE_VAGUE_PERCENTAGE', '1.0')
    AirlineToolsWithVagueDescriptions._selected_tools_cache = None
    
    tools_with_vague = AirlineToolsWithVagueDescriptions(airline_db)
    selected_tools = tools_with_vague._get_selected_tools(all_tool_names)
    
    assert len(selected_tools) == len(available_tools), (
        f"Expected all {len(available_tools)} tools for 100%, got {len(selected_tools)}"
    )
