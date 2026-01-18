# Vague Tool Descriptions for Airline Domain

This feature allows you to inject intentionally vague (but semantically equivalent) descriptions into a configurable percentage of airline tools to test LLM robustness.

## Configuration

The feature is controlled via the `AIRLINE_VAGUE_PERCENTAGE` environment variable:

- **Default**: `0.0` (disabled - no vague descriptions)
- **Range**: `0.0` to `1.0` (0% to 100%)
- **Seed**: Fixed at `42` for deterministic selection

## Usage

### Disable (Default)
```bash
# No environment variable needed - disabled by default
tau2 run --domain airline ...
```

### Enable with 20% of tools
```bash
# PowerShell (Windows)
$env:AIRLINE_VAGUE_PERCENTAGE = "0.2"
tau2 run --domain airline ...

# Bash (Linux/Mac)
export AIRLINE_VAGUE_PERCENTAGE=0.2
tau2 run --domain airline ...
```

### Enable with 50% of tools
```bash
# PowerShell (Windows)
$env:AIRLINE_VAGUE_PERCENTAGE = "0.5"
tau2 run --domain airline ...

# Bash (Linux/Mac)
export AIRLINE_VAGUE_PERCENTAGE=0.5
tau2 run --domain airline ...
```

### Enable for all tools (100%)
```bash
# PowerShell (Windows)
$env:AIRLINE_VAGUE_PERCENTAGE = "1.0"
tau2 run --domain airline ...

# Bash (Linux/Mac)
export AIRLINE_VAGUE_PERCENTAGE=1.0
tau2 run --domain airline ...
```

## How It Works

1. **Vague descriptions** are stored in `vague_tool_descriptions.json`
2. At runtime, the system:
   - Reads the `AIRLINE_VAGUE_PERCENTAGE` environment variable
   - Deterministically selects `ceil(percentage * num_tools)` tools using seed 42
   - Replaces the OpenAI function schema descriptions for selected tools
3. The selection is **cached per CLI run** - all tasks/trials in one invocation use the same subset

## Example Vague Descriptions

| Original | Vague |
|----------|-------|
| "Book a reservation" | "Arrange a travel accommodation entry" |
| "reservation_id" | "travel accommodation entry identifier" |
| "flight" | "travel segment" |
| "user" | "individual" |
| "passenger" | "traveler" |

## Testing

Run the test suite to verify the implementation:

```bash
pytest tests/test_domains/test_airline/test_vague_descriptions.py -v
```

## Files

- `vague_tool_descriptions.json` - Vague descriptions for all airline tools
- `src/tau2/domains/airline/environment.py` - Injection logic
- `tests/test_domains/test_airline/test_vague_descriptions.py` - Test suite
