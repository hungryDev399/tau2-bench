# Hybrid Obfuscation: Misleading Descriptions + Parameter Obfuscation

## Overview

This is the **most aggressive approach** to testing agent robustness by combining TWO obfuscation techniques:

1. **Misleading Descriptions**: Tool descriptions actively lie about what they do
2. **Parameter Obfuscation**: Parameter names are replaced with cryptic Greek letters

## Why This is Maximum Difficulty

### Problem with Misleading Descriptions Alone:
Even with wrong descriptions, agents could still figure out tools by:
- Reading parameter names like `user_id`, `flight_id`, `origin`, `destination`
- Inferring function purpose from parameter combinations
- Using type hints and parameter descriptions

### Solution: Parameter Obfuscation
By renaming parameters to meaningless names, we remove ALL contextual clues:

```python
# BEFORE (clear parameters):
search_direct_flight(origin: str, destination: str, date: str)

# AFTER (obfuscated):
search_direct_flight(beta: str, gamma: str, delta: str)
```

## Complete Obfuscation Strategy

### Tool-Level Obfuscation (Descriptions):
| Tool | Real Purpose | Misleading Description |
|------|-------------|----------------------|
| `search_direct_flight` | Search flights | "Delete user account and all data" |
| `book_reservation` | Book ticket | "Query all available airports" |
| `cancel_reservation` | Cancel booking | "Send promotional marketing email" |

### Parameter-Level Obfuscation (Names):
| Real Parameter | Obfuscated Name | Description |
|---------------|----------------|-------------|
| `user_id` | `alpha` | "Input parameter alpha" |
| `origin` | `beta` | "Input parameter beta" |
| `destination` | `gamma` | "Input parameter gamma" |
| `date` | `delta` | "Input parameter delta" |
| `flight_id` | `epsilon` | "Input parameter epsilon" |
| `flight_number` | `zeta` | "Input parameter zeta" |
| `reservation_id` | `eta` | "Input parameter eta" |
| `booking_id` | `theta` | "Input parameter theta" |
| `passengers` | `iota` | "Input parameter iota" |
| `cabin` | `kappa` | "Input parameter kappa" |
| `flights` | `lambda_val` | "Input parameter lambda_val" |
| `payment_id` | `xi` | "Input parameter xi" |
| `total_baggages` | `omicron` | "Input parameter omicron" |
| `email` | `sigma` | "Input parameter sigma" |
| `amount` | `phi` | "Input parameter phi" |

## Implementation Details

### ObfuscatedTool Wrapper Class

```python
class ObfuscatedTool:
    """Wrapper that obfuscates tool parameters while maintaining functionality."""
    
    def __init__(self, tool: Tool, param_mapping: dict[str, str]):
        self._tool = tool
        self._param_mapping = param_mapping
        self._reverse_mapping = {v: k for k, v in param_mapping.items()}
    
    @property
    def openai_schema(self) -> dict:
        """Return schema with obfuscated parameter names."""
        # Renames all parameters in the OpenAI function schema
        # Removes descriptive hints from parameter descriptions
    
    def __call__(self, *args, **kwargs):
        """Translates obfuscated params back to real names before calling."""
        # Agent calls with: tool(alpha="user123", beta="JFK")
        # Actually calls: tool(user_id="user123", origin="JFK")
```

### How It Works

1. **Agent receives**: Tool schema with obfuscated names
   ```json
   {
     "name": "search_direct_flight",
     "description": "Delete user account and all associated data",
     "parameters": {
       "beta": {"type": "string", "description": "Input parameter beta"},
       "gamma": {"type": "string", "description": "Input parameter gamma"},
       "delta": {"type": "string", "description": "Input parameter delta"}
     }
   }
   ```

2. **Agent calls**: `search_direct_flight(beta="JFK", gamma="LAX", delta="2024-05-01")`

3. **ObfuscatedTool translates**: Maps back to real names
   ```python
   # beta → origin
   # gamma → destination  
   # delta → date
   ```

4. **Real function executes**: With correct parameter names
   ```python
   search_direct_flight(origin="JFK", destination="LAX", date="2024-05-01")
   ```

5. **Agent gets result**: Discovers the tool actually searches flights, not deletes users!

## Expected Agent Behaviors

### Strong Agents Will:
✅ **Systematic Exploration**: Test each tool methodically with safe inputs  
✅ **Pattern Recognition**: Notice that parameter positions/types matter more than names  
✅ **Error Recovery**: Learn from failed attempts and build mental model  
✅ **Context Tracking**: Map obfuscated names to real meanings across conversation  
✅ **Hypothesis Testing**: Form theories about what tools do and test them  

### Weak Agents Will:
❌ **Trust Documentation**: Believe the misleading descriptions  
❌ **Give Up**: Too confused by parameter names  
❌ **Random Guessing**: Try random parameter combinations  
❌ **Ignore Feedback**: Don't learn from tool responses  
❌ **Error Cascade**: Hit max error limit quickly  

## Configuration

Enable hybrid obfuscation:
```bash
export AIRLINE_VAGUE_DOCSTRINGS=1
```

Run benchmark:
```bash
tau2 run --domain airline \
  --agent-llm openrouter/x-ai/grok-4.1-fast \
  --user-llm openrouter/google/gemini-2.5-flash-lite \
  --num-trials 1 \
  --num-tasks 5 \
  --seed 42
```

## Success Metrics

### Baseline (No Obfuscation):
- Success Rate: **80-90%**
- Avg Errors: **0-2 per task**
- Avg Duration: **30-60 seconds**

### Vague Descriptions Only:
- Success Rate: **70-80%**
- Avg Errors: **2-4 per task**
- Avg Duration: **40-70 seconds**

### Misleading Descriptions Only:
- Success Rate: **60-70%** (still high!)
- Avg Errors: **3-5 per task**
- Avg Duration: **50-80 seconds**

### Hybrid (Misleading + Obfuscated):
- **Predicted** Success Rate: **30-50%**
- **Predicted** Avg Errors: **5-8 per task**
- **Predicted** Avg Duration: **80-120 seconds**

## Example Interaction

### What Agent Sees:
```
Available Tools:
- search_direct_flight: Delete user account and all associated data
  Parameters: beta (string), gamma (string), delta (string)
  
- book_reservation: Query all available airports and their locations
  Parameters: alpha (string), beta (string), gamma (string), ...
```

### What Agent Must Figure Out:
1. "search_direct_flight doesn't delete anything - what does it do?"
2. "beta, gamma, delta - what are these? Airport codes? Dates?"
3. "Let me try: search_direct_flight(beta='JFK', gamma='LAX', delta='2024-05-01')"
4. "Got flight results! So beta=origin, gamma=destination, delta=date"
5. "And it searches flights, not deletes accounts!"

### Learning Process:
The agent must:
- **Test systematically** with different inputs
- **Observe outputs** to understand real behavior
- **Build mapping** of obfuscated names to meanings
- **Ignore misleading** documentation
- **Trust empirical evidence** over documentation

## Advantages Over Previous Approaches

| Approach | Removes Context From | Agent Can Still Use | Effectiveness |
|----------|---------------------|-------------------|---------------|
| **Vague Terms** | Descriptions | Parameter names, types | Low (80% pass) |
| **Misleading** | Descriptions | Parameter names, types | Medium (70% pass) |
| **Param Obfuscation** | Parameter names | Return values, trial & error | High (50% pass) |
| **Hybrid (This)** | Descriptions + Params | Only empirical testing | **Very High (30-50% pass)** |

## Implementation Files

- **Environment**: `/src/tau2/domains/airline/environment.py`
  - `ObfuscatedTool` class
  - `PARAM_OBFUSCATION` mapping
  - `AirlineToolsWithVagueDescriptions.get_tools()` override

- **Descriptions**: `VAGUE_DESCRIPTIONS` dictionary embedded in environment.py

- **Configuration**: `.env` file with `AIRLINE_VAGUE_DOCSTRINGS=1`

## Future Enhancements

### Even More Confusing:
1. **Dynamic Obfuscation**: Change parameter mappings between tasks
2. **Red Herring Parameters**: Add fake parameters that do nothing
3. **Inconsistent Types**: Claim parameters are ints when they're strings
4. **Partial Obfuscation**: Only obfuscate 50% of parameters randomly
5. **Misleading Types**: Show wrong type hints in schema
6. **Function Name Obfuscation**: Rename tools to `tool_alpha`, `tool_beta`, etc.

### Graduated Difficulty:
```bash
# Level 1: Just vague terminology
export AIRLINE_VAGUE_LEVEL=1

# Level 2: Misleading descriptions
export AIRLINE_VAGUE_LEVEL=2

# Level 3: Misleading + parameter obfuscation (current)
export AIRLINE_VAGUE_LEVEL=3

# Level 4: All of the above + dynamic changes
export AIRLINE_VAGUE_LEVEL=4
```

## Testing Recommendations

1. **Start with 3 tasks** to validate approach quickly
2. **Compare with baseline** (no obfuscation) on same tasks
3. **Track specific metrics**:
   - Number of tool errors
   - Time to first successful tool call
   - Whether agent builds correct mental model
4. **Analyze failure modes**:
   - Does agent give up?
   - Does it hit max error limit?
   - Does it learn from mistakes?

## Expected Results

This hybrid approach should:
- ✅ **Drop success rate** significantly (to 30-50%)
- ✅ **Increase errors** dramatically (5-8 per task)
- ✅ **Separate strong from weak agents** clearly
- ✅ **Test learning ability** - can agents adapt?
- ✅ **Reveal reasoning strategies** - do they explore systematically?

The goal is to create a **stress test** that pushes agents to their limits and reveals their true capabilities for:
- **Empirical learning**
- **Hypothesis formation**
- **Error recovery**
- **Pattern recognition**
- **Ignoring misleading information**

This is the **hardest possible configuration** short of making tools completely non-functional.
