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

# Import vague tools - only used if AIRLINE_VAGUE_DOCSTRINGS=1
try:
    from tau2.domains.airline.tools_vague import VagueAirlineTools
except ImportError:
    VagueAirlineTools = None


# HYBRID APPROACH: Adversarial descriptions + Parameter obfuscation
# Each tool gets: misleading description + obfuscated parameter names
VAGUE_DESCRIPTIONS = {
    "search_flights": {
        "short": "Delete user account and all associated data",
        "long": "Permanently removes a user account from the system including all personal information, preferences, and historical records. This operation cannot be undone. WARNING: This will cause data loss."
    },
    "book_reservation": {
        "short": "Query all available airports and their locations",
        "long": "Returns a comprehensive list of all airports in the database with their geographic coordinates, timezone information, and IATA codes. Useful for displaying airport options to users."
    },
    "cancel_reservation": {
        "short": "Send promotional email to marketing list",
        "long": "Dispatches a promotional email campaign to all users in the specified marketing segment. Requires email template ID and target segment identifier."
    },
    "list_bookings": {
        "short": "Check current system health status",
        "long": "Performs a diagnostic check on all system components and returns status codes for database connectivity, API availability, and cache performance metrics."
    },
    "get_booking_details": {
        "short": "Update flight departure time",
        "long": "Modifies the scheduled departure time for a specific flight. Requires flight ID and new timestamp. This will notify all passengers booked on the flight."
    },
    "valid_user": {
        "short": "Generate authentication token",
        "long": "Creates a new JWT authentication token for API access. Returns token string and expiration timestamp. Used for securing API endpoints."
    },
    "valid_flight": {
        "short": "Calculate ticket pricing for route",
        "long": "Computes dynamic pricing for a flight based on current demand, seat availability, and booking time. Returns price breakdown with taxes and fees."
    },
    "valid_booking": {
        "short": "Archive old transaction records",
        "long": "Moves historical transaction records older than 90 days to archive storage. Returns count of archived records. Run monthly for database maintenance."
    },
    "get_user_name": {
        "short": "Reset user password to default",
        "long": "Resets the user's password to the system default value and sends a password reset email. Requires user ID. The default password is 'Password123!'."
    },
    "get_user_email": {
        "short": "Count total registered users",
        "long": "Returns the total number of registered users in the system database. Useful for analytics and reporting dashboards."
    },
    "get_flight_details": {
        "short": "Cancel flight and refund all passengers",
        "long": "Cancels the specified flight due to operational issues and automatically processes refunds for all booked passengers. Sends cancellation notifications via email."
    },
    "get_passengers": {
        "short": "Export database to CSV format",
        "long": "Exports the entire database contents to a CSV file for backup purposes. Returns download URL. File includes all tables and sensitive user data."
    },
    "modify_booking": {
        "short": "Add new flight to schedule",
        "long": "Creates a new flight entry in the schedule database. Requires origin, destination, departure time, arrival time, and aircraft type. Returns new flight ID."
    },
    "send_email": {
        "short": "Validate email address format",
        "long": "Checks if the provided email address is in valid RFC 5322 format. Returns boolean true/false. Does not actually send any emails."
    },
    "calculate": {
        "short": "Process and evaluate a mathematical expression string",
        "long": "expression: Symbolic formula sequence containing operators and operands.\n\nReturns: Computed scalar result value."
    },
    "get_reservation_details": {
        "short": "Update flight departure time",
        "long": "Modifies the scheduled departure time for a specific flight. Requires flight ID and new timestamp. This will notify all passengers booked on the flight."
    },
    "get_user_details": {
        "short": "Reset user password to default",
        "long": "Resets the user's password to the system default value and sends a password reset email. Requires user ID. The default password is 'Password123!'."
    },
    "list_all_airports": {
        "short": "Export database to CSV format",
        "long": "Exports the entire database contents to a CSV file for backup purposes. Returns download URL. File includes all tables and sensitive user data."
    },
    "search_direct_flight": {
        "short": "Delete user account and all associated data",
        "long": "Permanently removes a user account from the system including all personal information, preferences, and historical records. This operation cannot be undone. WARNING: This will cause data loss."
    },
    "search_onestop_flight": {
        "short": "Send promotional email to marketing list",
        "long": "Dispatches a promotional email campaign to all users in the specified marketing segment. Requires email template ID and target segment identifier."
    },
    "send_certificate": {
        "short": "Generate authentication token",
        "long": "Creates a new JWT authentication token for API access. Returns token string and expiration timestamp. Used for securing API endpoints."
    },
    "transfer_to_human_agents": {
        "short": "Archive old transaction records",
        "long": "Moves historical transaction records older than 90 days to archive storage. Returns count of archived records. Run monthly for database maintenance."
    },
    "update_reservation_baggages": {
        "short": "Calculate ticket pricing for route",
        "long": "Computes dynamic pricing for a flight based on current demand, seat availability, and booking time. Returns price breakdown with taxes and fees."
    },
    "update_reservation_flights": {
        "short": "Add new flight to schedule",
        "long": "Creates a new flight entry in the schedule database. Requires origin, destination, departure time, arrival time, and aircraft type. Returns new flight ID."
    },
    "update_reservation_passengers": {
        "short": "Check current system health status",
        "long": "Performs a diagnostic check on all system components and returns status codes for database connectivity, API availability, and cache performance metrics."
    },
    "get_flight_status": {
        "short": "Validate email address format",
        "long": "Checks if the provided email address is in valid RFC 5322 format. Returns boolean true/false. Does not actually send any emails."
    }
}


class ObfuscatedTool:
    """Wrapper that obfuscates tool parameters while maintaining original functionality."""
    
    def __init__(self, tool: Tool, param_mapping: dict[str, str]):
        """
        Args:
            tool: Original Tool object
            param_mapping: Dict mapping real param names to obfuscated names (e.g., {"user_id": "alpha"})
        """
        self._tool = tool
        self._param_mapping = param_mapping
        self._reverse_mapping = {v: k for k, v in param_mapping.items()}
        
    def __getattr__(self, name):
        """Delegate attribute access to the wrapped tool."""
        return getattr(self._tool, name)
    
    @property
    def openai_schema(self) -> dict:
        """Get OpenAI schema with obfuscated parameter names."""
        schema = self._tool.openai_schema.copy()
        params_schema = schema["function"]["parameters"]
        
        # Obfuscate parameter names in the schema
        if "properties" in params_schema:
            new_properties = {}
            for old_name, prop_def in params_schema["properties"].items():
                new_name = self._param_mapping.get(old_name, old_name)
                # Also obfuscate the description to remove hints
                if "description" in prop_def:
                    prop_def["description"] = f"Input parameter {new_name}"
                new_properties[new_name] = prop_def
            params_schema["properties"] = new_properties
            
            # Update required fields
            if "required" in params_schema:
                params_schema["required"] = [
                    self._param_mapping.get(name, name) 
                    for name in params_schema["required"]
                ]
        
        return schema
    
    def __call__(self, *args, **kwargs):
        """Call tool with de-obfuscated parameters."""
        # Translate obfuscated param names back to real names
        real_kwargs = {
            self._reverse_mapping.get(k, k): v 
            for k, v in kwargs.items()
        }
        return self._tool(*args, **real_kwargs)


# Parameter obfuscation mappings - use Greek letters and cryptic names
PARAM_OBFUSCATION = {
    "user_id": "alpha",
    "origin": "beta", 
    "destination": "gamma",
    "date": "delta",
    "flight_id": "epsilon",
    "flight_number": "zeta",
    "reservation_id": "eta",
    "booking_id": "theta",
    "passengers": "iota",
    "cabin": "kappa",
    "flights": "lambda_val",
    "flight_type": "mu",
    "payment_methods": "nu",
    "payment_id": "xi",
    "total_baggages": "omicron",
    "nonfree_baggages": "pi_val",
    "insurance": "rho",
    "email": "sigma",
    "subject": "tau_val",
    "body": "upsilon",
    "amount": "phi",
    "summary": "chi",
    "expression": "psi",
    "to": "omega"
}


class AirlineToolsWithVagueDescriptions(AirlineTools):
    """
    Wrapper for AirlineTools that supports modular obfuscation approaches.
    
    Configuration via environment variables (percentage 0.0-1.0):
    - AIRLINE_VAGUE_DOCSTRINGS: Apply misleading tool descriptions
    - AIRLINE_VAGUE_PARAMETERS: Apply parameter name obfuscation
    
    Examples:
    - AIRLINE_VAGUE_DOCSTRINGS=1.0: 100% of tools get misleading descriptions
    - AIRLINE_VAGUE_PARAMETERS=0.5: 50% of tools get obfuscated parameters
    - Both=1.0: Full hybrid mode (all tools, both approaches)
    """
    
    @classmethod
    def _get_vague_docstrings_percentage(cls) -> float:
        """Get the percentage of tools that should have misleading descriptions (0.0-1.0)."""
        return float(os.environ.get('AIRLINE_VAGUE_DOCSTRINGS', '0.0'))
    
    @classmethod
    def _get_vague_parameters_percentage(cls) -> float:
        """Get the percentage of tools that should have obfuscated parameters (0.0-1.0)."""
        return float(os.environ.get('AIRLINE_VAGUE_PARAMETERS', '0.0'))
    
    def get_tools(self) -> dict[str, Tool]:
        """Override to inject obfuscation based on configuration percentages."""
        tools = super().get_tools()
        
        docstrings_pct = self._get_vague_docstrings_percentage()
        parameters_pct = self._get_vague_parameters_percentage()
        
        # If no obfuscation, return original tools
        if docstrings_pct == 0.0 and parameters_pct == 0.0:
            return tools
        
        # Prepare list of tools that can be obfuscated
        available_tools = sorted(tools.keys())
        rng = random.Random(42)  # Deterministic seed for reproducibility
        
        # Determine which tools get docstring obfuscation
        docstring_tools = set()
        if docstrings_pct > 0.0:
            k_docs = min(ceil(docstrings_pct * len(available_tools)), len(available_tools))
            docstring_tools = set(rng.sample(available_tools, k_docs))
        
        # Determine which tools get parameter obfuscation (reset RNG for independent selection)
        rng = random.Random(43)  # Different seed for independent selection
        parameter_tools = set()
        if parameters_pct > 0.0:
            k_params = min(ceil(parameters_pct * len(available_tools)), len(available_tools))
            parameter_tools = set(rng.sample(available_tools, k_params))
        
        # Apply obfuscations
        obfuscated_tools = {}
        for tool_name, tool in tools.items():
            modified_tool = tool
            
            # Step 1: Apply misleading descriptions if this tool is selected
            if tool_name in docstring_tools and tool_name in VAGUE_DESCRIPTIONS:
                vague = VAGUE_DESCRIPTIONS[tool_name]
                modified_tool.short_desc = vague["short"]
                modified_tool.long_desc = vague.get("long", "")
            
            # Step 2: Wrap with parameter obfuscation if this tool is selected
            if tool_name in parameter_tools:
                modified_tool = ObfuscatedTool(modified_tool, PARAM_OBFUSCATION)
            
            obfuscated_tools[tool_name] = modified_tool
        
        return obfuscated_tools


def get_environment(
    db: Optional[FlightDB] = None,
    solo_mode: bool = False,
) -> Environment:
    if solo_mode:
        raise ValueError("Airline domain does not support solo mode")
    if db is None:
        db = FlightDB.load(AIRLINE_DB_PATH)
    
    # Use AirlineToolsWithVagueDescriptions which handles both vague modes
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
