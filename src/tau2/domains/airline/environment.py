# Copyright Sierra
import json
import os
import random
from math import ceil
from pathlib import Path
from typing import Optional

from tau2.data_model.tasks import Task
from tau2.domains.airline.data_model import FlightDB
from tau2.domains.airline.tools import AirlineTools
from tau2.domains.airline.utils import (
    AIRLINE_DB_PATH,
    AIRLINE_POLICY_PATH,
    AIRLINE_TASK_SET_PATH,
    AIRLINE_VAGUE_TOOL_DESCRIPTIONS_PATH,
)
from tau2.environment.environment import Environment
from tau2.environment.tool import Tool
from tau2.utils import load_file


class AirlineToolsWithVagueDescriptions(AirlineTools):
    """Wrapper for AirlineTools that injects vague descriptions for a configurable subset.
    
    Configure via environment variable:
        AIRLINE_VAGUE_PERCENTAGE: Float between 0.0 and 1.0 (default: 0.0 = disabled)
        Example: export AIRLINE_VAGUE_PERCENTAGE=0.2  # Use vague descriptions for 20% of tools
    """
    
    _vague_descriptions_cache: Optional[dict] = None
    _selected_tools_cache: Optional[set] = None
    
    @classmethod
    def _get_vague_percentage(cls) -> float:
        """Get the percentage of tools to make vague from environment variable.
        
        Default: 0.0 (disabled)
        Set AIRLINE_VAGUE_PERCENTAGE environment variable to change (e.g., 0.2 for 20%)
        """
        return float(os.environ.get('AIRLINE_VAGUE_PERCENTAGE', '0.0'))
    
    @classmethod
    def _load_vague_descriptions(cls) -> dict:
        """Load vague descriptions from JSON file (cached)."""
        if cls._vague_descriptions_cache is None:
            with open(AIRLINE_VAGUE_TOOL_DESCRIPTIONS_PATH, "r") as f:
                cls._vague_descriptions_cache = json.load(f)
        return cls._vague_descriptions_cache
    
    @classmethod
    def _get_selected_tools(cls, all_tool_names: list[str]) -> set[str]:
        """Deterministically select tools using seed 42 based on AIRLINE_VAGUE_PERCENTAGE (cached per tool list)."""
        if cls._selected_tools_cache is None:
            percentage = cls._get_vague_percentage()
            
            # If percentage is 0, return empty set (disabled)
            if percentage == 0.0:
                cls._selected_tools_cache = set()
                return cls._selected_tools_cache
            
            vague_descriptions = cls._load_vague_descriptions()
            # Only consider tools that have vague descriptions
            available_tools = sorted([name for name in all_tool_names if name in vague_descriptions])
            k = ceil(percentage * len(available_tools))
            
            # Ensure we don't try to select more tools than available
            k = min(k, len(available_tools))
            
            if k > 0:
                rng = random.Random(42)
                cls._selected_tools_cache = set(rng.sample(available_tools, k))
            else:
                cls._selected_tools_cache = set()
        return cls._selected_tools_cache
    
    def get_tools(self) -> dict[str, Tool]:
        """Override to inject vague descriptions for selected 20% subset."""
        tools = super().get_tools()
        
        # Get the selected 20% subset (deterministic, seed=42)
        selected_tools = self._get_selected_tools(list(tools.keys()))
        vague_descriptions = self._load_vague_descriptions()
        
        # Replace descriptions for selected tools
        for tool_name in selected_tools:
            if tool_name in tools and tool_name in vague_descriptions:
                tool = tools[tool_name]
                vague_desc = vague_descriptions[tool_name]
                
                # Always replace short description
                if "short" in vague_desc:
                    tool.short_desc = vague_desc["short"]
                
                # Replace long description only if tool originally has one
                if "long" in vague_desc and tool.long_desc:
                    tool.long_desc = vague_desc["long"]
        
        return tools


def get_environment(
    db: Optional[FlightDB] = None,
    solo_mode: bool = False,
) -> Environment:
    if solo_mode:
        raise ValueError("Airline domain does not support solo mode")
    if db is None:
        db = FlightDB.load(AIRLINE_DB_PATH)
    tools = AirlineToolsWithVagueDescriptions(db)
    with open(AIRLINE_POLICY_PATH, "r") as fp:
        policy = fp.read()
    return Environment(
        domain_name="airline",
        policy=policy,
        tools=tools,
    )


def get_tasks(task_split_name: Optional[str] = "base") -> list[Task]:
    tasks = load_file(AIRLINE_TASK_SET_PATH)
    tasks = [Task.model_validate(task) for task in tasks]
    if task_split_name is None:
        return tasks
    task_splits = get_tasks_split()
    if task_split_name not in task_splits:
        raise ValueError(
            f"Invalid task split name: {task_split_name}. Valid splits are: {task_splits.keys()}"
        )
    return [task for task in tasks if task.id in task_splits[task_split_name]]


def get_tasks_split() -> dict[str, list[str]]:
    split_file = (
        Path(AIRLINE_TASK_SET_PATH).parent
        / f"split_{Path(AIRLINE_TASK_SET_PATH).stem}.json"
    )
    return load_file(split_file)
