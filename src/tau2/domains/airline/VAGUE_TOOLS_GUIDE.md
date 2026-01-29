# Vague Tool Docstrings for Airline Domain

This feature provides **two approaches** for testing agent robustness with unclear tool documentation.

## Approach 1: Vague Docstrings (NEW - Recommended)

Uses a completely separate tool class (`VagueAirlineTools`) with rewritten docstrings for ALL tools.

### Enable:
```bash
export AIRLINE_VAGUE_DOCSTRINGS=1
tau2 run --domain airline --agent-llm MODEL --user-llm MODEL --num-trials 1 --num-tasks 5
```

### Advantages:
- ✅ **Affects ALL tools** - No partial selection needed
- ✅ **More impactful** - Complete docstring control
- ✅ **Cleaner implementation** - Separate class, easier to maintain
- ✅ **Can be more confusing** - Not limited to descriptions only
- ✅ **No JSON mapping** - Direct Python implementation

### How it works:
- Uses `VagueAirlineTools` class from `tools_vague.py`
- Inherits from `AirlineTools` so behavior is identical
- Only docstrings are changed
- Example transformations:
  - "Book a reservation" → "Finalize and persist a composite transit itinerary"
  - "user_id: The ID of the user" → "user_id: Primary account holder key reference"

## Approach 2: Percentage-Based Description Replacement (OLD)

Uses JSON file to replace descriptions for a subset of tools.

### Enable:
```bash
export AIRLINE_VAGUE_PERCENTAGE=0.2  # 20% of tools
tau2 run --domain airline --agent-llm MODEL --user-llm MODEL --num-trials 1 --num-tasks 5
```

### Advantages:
- ✅ **Configurable percentage** - Test with 20%, 50%, 100%
- ✅ **JSON-based** - Easy to edit without touching code
- ✅ **Deterministic selection** - Same tools chosen each time (seed=42)

### How it works:
- Reads `vague_tool_descriptions.json`
- Selects N% of tools (using seed 42)
- Replaces `short_desc` and `long_desc` for selected tools

## Comparison

| Feature | Vague Docstrings | Percentage-Based |
|---------|------------------|------------------|
| Coverage | 100% of tools | Configurable % |
| Implementation | Python class | JSON mapping |
| Flexibility | Full docstring control | Description text only |
| Difficulty | Can be very confusing | Moderately confusing |
| Maintenance | Edit Python file | Edit JSON file |

## Which Should You Use?

- **For research/testing**: Use **Vague Docstrings** (Approach 1) - more impactful
- **For gradual difficulty**: Use **Percentage-Based** (Approach 2) - test incremental confusion

## Files

### Vague Docstrings (NEW):
- `src/tau2/domains/airline/tools_vague.py` - Vague tool implementations
- `src/tau2/domains/airline/environment.py` - Environment loader (checks AIRLINE_VAGUE_DOCSTRINGS)

### Percentage-Based (OLD):
- `data/tau2/domains/airline/vague_tool_descriptions.json` - Vague descriptions
- `src/tau2/domains/airline/environment.py` - Description replacement logic

## Examples

### Test with vague docstrings on all tools:
```bash
export AIRLINE_VAGUE_DOCSTRINGS=1
tau2 run --domain airline --agent-llm openrouter/x-ai/grok-beta --user-llm openrouter/google/gemini-2.5-flash-lite --num-trials 1 --num-tasks 3
```

### Test with 50% vague descriptions:
```bash
export AIRLINE_VAGUE_PERCENTAGE=0.5
tau2 run --domain airline --agent-llm openrouter/x-ai/grok-beta --user-llm openrouter/google/gemini-2.5-flash-lite --num-trials 1 --num-tasks 3
```

### Disable all vague features:
```bash
unset AIRLINE_VAGUE_DOCSTRINGS
unset AIRLINE_VAGUE_PERCENTAGE
tau2 run --domain airline --agent-llm openrouter/x-ai/grok-beta --user-llm openrouter/google/gemini-2.5-flash-lite --num-trials 1 --num-tasks 3
```

## Creating Your Own Vague Descriptions

### For Docstring Approach:
Edit `src/tau2/domains/airline/tools_vague.py` and modify the docstrings in the `VagueAirlineTools` class.

### For JSON Approach:
Edit `data/tau2/domains/airline/vague_tool_descriptions.json` and update the descriptions.

## Testing

```bash
# Run tests
pytest tests/test_domains/test_airline/test_vague_descriptions.py -v

# View a simulation to check docstrings
tau2 view
```
