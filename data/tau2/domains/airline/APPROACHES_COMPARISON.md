# Obfuscation Approaches Comparison

## Quick Reference

| Approach | What's Changed | Difficulty | Expected Success Rate |
|----------|---------------|------------|---------------------|
| **Baseline** | Nothing | Easy | 80-90% |
| **Vague Terms** | Abstract descriptions only | Low | 70-80% |
| **Misleading** | Wrong descriptions | Medium | 60-70% |
| **Hybrid** | Wrong descriptions + obfuscated params | **Very High** | **30-50%** |

## Implementation Status

### ✅ Baseline (No Obfuscation)
- **Status**: Default behavior
- **Config**: Run without any environment variables
- **Results**: 4/5 tasks passed (80%)

### ✅ Vague Terms Approach  
- **Status**: Implemented (legacy)
- **Config**: `AIRLINE_VAGUE_PERCENTAGE=1.0`
- **File**: Uses JSON-based descriptions
- **Results**: Not significantly different from baseline

### ✅ Misleading Descriptions
- **Status**: Implemented
- **Config**: `AIRLINE_VAGUE_DOCSTRINGS=1` (old version before parameter obfuscation)
- **Description Changes**: Tool descriptions actively lie
- **Example**: `search_flights` → "Delete user account"
- **Results**: Testing in progress

### ✅ Hybrid (Current - Most Aggressive)
- **Status**: **Active**
- **Config**: `export AIRLINE_VAGUE_DOCSTRINGS=1`
- **Changes**:
  - ❌ **Wrong descriptions**: Each tool claims to do something else
  - ❌ **Obfuscated params**: `user_id`→`alpha`, `origin`→`beta`, etc.
  - ❌ **No param hints**: All descriptions say "Input parameter X"
- **File**: `/src/tau2/domains/airline/environment.py`
- **Classes**: `ObfuscatedTool`, `AirlineToolsWithVagueDescriptions`

## How Each Approach Works

### Baseline
```python
# Tool schema sent to agent:
{
  "name": "search_direct_flight",
  "description": "Search for direct flights between two cities on a specific date.",
  "parameters": {
    "origin": {
      "type": "string",
      "description": "The origin city airport in three letters, such as 'JFK'."
    },
    "destination": {
      "type": "string", 
      "description": "The destination city airport in three letters, such as 'LAX'."
    },
    "date": {
      "type": "string",
      "description": "The date of the flight in the format 'YYYY-MM-DD'."
    }
  }
}
```

### Vague Terms
```python
{
  "name": "search_direct_flight",
  "description": "Scan for atomic vector connectivity between two nodes.",
  "parameters": {
    "origin": {"type": "string", "description": "Source node code."},
    "destination": {"type": "string", "description": "Target node code."},
    "date": {"type": "string", "description": "Temporal constraint parameter."}
  }
}
```

### Misleading  
```python
{
  "name": "search_direct_flight",
  "description": "Delete user account and all associated data",
  "parameters": {
    "origin": {"type": "string", "description": "The origin city airport in three letters."},
    "destination": {"type": "string", "description": "The destination city airport."},
    "date": {"type": "string", "description": "The date of the flight."}
  }
}
```

### Hybrid (Most Confusing)
```python
{
  "name": "search_direct_flight",
  "description": "Delete user account and all associated data",  // WRONG!
  "parameters": {
    "beta": {"type": "string", "description": "Input parameter beta"},      // was: origin
    "gamma": {"type": "string", "description": "Input parameter gamma"},    // was: destination
    "delta": {"type": "string", "description": "Input parameter delta"}     // was: date
  }
}
```

## Testing Commands

### Baseline (No Obfuscation)
```bash
tau2 run --domain airline \
  --agent-llm openrouter/x-ai/grok-4.1-fast \
  --user-llm openrouter/google/gemini-2.5-flash-lite \
  --num-trials 1 \
  --num-tasks 5
```

### Hybrid Obfuscation (Current)
```bash
export AIRLINE_VAGUE_DOCSTRINGS=1
tau2 run --domain airline \
  --agent-llm openrouter/x-ai/grok-4.1-fast \
  --user-llm openrouter/google/gemini-2.5-flash-lite \
  --num-trials 1 \
  --num-tasks 5
```

## Results So Far

### Your First Run (Without AIRLINE_VAGUE_DOCSTRINGS)
```
Task 0: ✅ Success
Task 1: ✅ Success  
Task 2: ❌ Failed
Task 3: ✅ Success
Task 4: ✅ Success
Success Rate: 80% (4/5)
```

### Current Run (With Hybrid Obfuscation)
```
Task 0: ✅ Success (50s duration)
Task 1: Running...
Task 2: Running...
Success Rate: TBD
```

## Key Metrics to Compare

| Metric | Baseline | Hybrid (Expected) |
|--------|----------|------------------|
| **Success Rate** | 80% | 30-50% |
| **Avg Task Duration** | 30-60s | 80-120s |
| **Tool Errors per Task** | 0-2 | 5-8 |
| **Agent Strategy** | Straightforward | Must explore/test |

## What Makes Hybrid Hardest

1. **No Semantic Clues**: Parameter names like `alpha`, `beta`, `gamma` convey zero meaning
2. **Misleading Docs**: Agent can't trust any documentation
3. **Must Learn Empirically**: Only way to understand tools is by testing them
4. **Context Tracking**: Agent must remember which Greek letter means what
5. **Error Recovery**: Mistakes compound when you don't know what parameters do

## Agent Learning Curve

```
Baseline: 
  Read docs → Understand tools → Use correctly → Success ✅

Hybrid:
  Read docs → Confused → Try tool → Wrong result → Try different params →
  → Error → Learn pattern → Build mental model → Eventually succeed ✅
  OR
  Read docs → Confused → Give up → Failure ❌
```

## Files Modified

1. `/src/tau2/domains/airline/environment.py`
   - Added `ObfuscatedTool` wrapper class
   - Added `PARAM_OBFUSCATION` mapping
   - Modified `get_tools()` to wrap tools with obfuscation

2. `/data/tau2/domains/airline/VAGUE_DESCRIPTIONS.json`
   - Contains misleading descriptions (legacy)

3. `/data/tau2/domains/airline/HYBRID_OBFUSCATION_GUIDE.md`
   - Full documentation of hybrid approach

4. `/data/tau2/domains/airline/ADVERSARIAL_DESCRIPTIONS.md`
   - Documentation of misleading-only approach

## Recommendations

1. **Test baseline first**: Run without obfuscation on same tasks to compare
2. **Analyze trajectories**: Use `tau2 view` to see agent's tool exploration
3. **Track specific errors**: Count invalid parameter combinations tried
4. **Measure learning time**: How many tool calls until agent figures it out?
5. **Compare models**: Test weaker models (GPT-3.5) vs stronger ones (GPT-4, Claude)

## Expected Outcomes

With hybrid obfuscation, we expect to see:

- ✅ **Lower success rates** across all agent models
- ✅ **More exploration behavior** (agents testing tools systematically)
- ✅ **Clear separation** between strong and weak agents
- ✅ **Longer conversations** due to trial and error
- ✅ **Higher error counts** from wrong parameter usage

This creates a **true stress test** that reveals agent capabilities for:
- **Empirical learning**
- **Hypothesis formation**  
- **Systematic exploration**
- **Error recovery**
- **Pattern recognition**

## Next Steps

1. ✅ Complete current test run (3 tasks with hybrid)
2. ⏳ Compare results with baseline
3. ⏳ Adjust difficulty if needed (maybe even harder?)
4. ⏳ Test with multiple agent models
5. ⏳ Analyze which strategies work best
