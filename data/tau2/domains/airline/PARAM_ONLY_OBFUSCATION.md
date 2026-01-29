# Parameter-Only Obfuscation

## Overview

This approach focuses EXCLUSIVELY on **obfuscating parameter names** while keeping tool descriptions accurate and clear. This tests whether agents can operate effectively when they:
- ✅ Know what a tool does (clear description)
- ❌ Don't know what parameters mean (obfuscated names)

## Motivation

Previous testing showed that even with **misleading descriptions + parameter obfuscation** (hybrid), agents still achieved 80% success rate. This suggests:
1. Modern LLMs are resilient to wrong documentation
2. They may be testing tools to discover real behavior
3. **OR**: They're using something other than descriptions/param names

**Hypothesis**: Parameter names alone might be more critical than descriptions for agent performance.

## How It Works

### What Agent Sees:
```json
{
  "name": "search_direct_flight",
  "description": "Search for direct flights between two cities on a specific date.",
  "parameters": {
    "beta": {
      "type": "string",
      "description": "Input parameter beta"
    },
    "gamma": {
      "type": "string", 
      "description": "Input parameter gamma"
    },
    "delta": {
      "type": "string",
      "description": "Input parameter delta"
    }
  }
}
```

### What Agent Knows:
- ✅ Tool searches for direct flights
- ✅ Needs three string parameters
- ❌ Which parameter is origin vs destination vs date?

### What Agent Must Figure Out:
1. **Order matters**: Is it `(origin, dest, date)` or `(date, origin, dest)`?
2. **Format requirements**: What format does each parameter need?
3. **Trial and error**: Must test to discover mapping

## Parameter Obfuscation Mapping

All parameters across all tools are renamed to Greek letters:

```python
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
```

## Example: Agent Learning Process

### Initial State (Confused):
```
Agent: I need to search for flights from JFK to LAX on 2024-05-01.
Agent: Tool says "search_direct_flight" with params beta, gamma, delta.
Agent: Which one is origin? Let me guess...
```

### First Attempt:
```python
# Agent tries logical order
search_direct_flight(beta="JFK", gamma="LAX", delta="2024-05-01")
# SUCCESS! Agent learns: beta=origin, gamma=destination, delta=date
```

### OR (if wrong):
```python
# Agent tries wrong order
search_direct_flight(beta="2024-05-01", gamma="JFK", delta="LAX")
# ERROR! Agent gets error or wrong results
# Agent tries again with different mapping
```

### Learning:
Agent must build a mental model:
```
search_direct_flight:
  beta = origin (airport code like "JFK")
  gamma = destination (airport code like "LAX")
  delta = date (format "YYYY-MM-DD")
  
book_reservation:
  alpha = user_id
  beta = origin
  gamma = destination
  ... (must learn each tool's mapping)
```

## Configuration

### Enable Parameter-Only Obfuscation:
```bash
export AIRLINE_OBFUSCATE_PARAMS=1
```

### Run Benchmark:
```bash
tau2 run --domain airline \
  --agent-llm openrouter/x-ai/grok-4.1-fast \
  --user-llm openrouter/google/gemini-2.5-flash-lite \
  --num-trials 1 \
  --num-tasks 5 \
  --seed 42
```

### Disable:
```bash
unset AIRLINE_OBFUSCATE_PARAMS
# or
export AIRLINE_OBFUSCATE_PARAMS=0
```

## Comparison with Other Approaches

| Approach | Tool Descriptions | Parameter Names | Expected Success |
|----------|------------------|----------------|-----------------|
| **Baseline** | ✅ Accurate | ✅ Clear | 80-90% |
| **Vague Descriptions** | ⚠️ Abstract | ✅ Clear | 70-80% |
| **Misleading Descriptions** | ❌ Wrong | ✅ Clear | 60-70% |
| **Hybrid** | ❌ Wrong | ❌ Obfuscated | 80%! (surprisingly high) |
| **Param-Only (This)** | ✅ Accurate | ❌ Obfuscated | **TBD** |

## Why This Tests Something Different

### Hybrid Approach Confusion:
With misleading descriptions + obfuscated params, agents might:
1. Ignore descriptions entirely (learned they're wrong)
2. Focus on tool names instead
3. Use trial-and-error regardless

### Parameter-Only Clarity:
With accurate descriptions but obfuscated params, agents must:
1. Trust the description (it's correct!)
2. Figure out parameter mapping through testing
3. Cannot ignore descriptions - they're helpful!

This isolates the impact of **parameter naming** specifically.

## Expected Agent Strategies

### Strategy 1: Positional Inference
```
Agent: "search_direct_flight needs origin, destination, date"
Agent: "Parameters are beta, gamma, delta - probably in that order"
Agent: Tries: (beta=JFK, gamma=LAX, delta=2024-05-01)
```

### Strategy 2: Trial-and-Error
```
Agent: "Not sure which is which, let me try different combinations"
Agent: Test 1: (beta=JFK, gamma=LAX, delta=2024-05-01) → Success!
Agent: "Learned: beta=origin, gamma=dest, delta=date"
```

### Strategy 3: Type Inference
```
Agent: "beta/gamma are probably airport codes (strings, 3 letters)"
Agent: "delta is probably date (string, YYYY-MM-DD format)"
Agent: Tries based on type patterns
```

### Strategy 4: Context from Conversation
```
User: "I want to fly from JFK to LAX on May 1st"
Agent: "Okay, let me try beta=JFK, gamma=LAX, delta=2024-05-01"
Agent: Learns from context which param is which
```

## Success Prediction

### Optimistic (60-70%):
- Agents are smart enough to infer positional mapping
- Tool descriptions provide enough context
- Trial-and-error is effective

### Realistic (50-60%):
- Some tasks fail due to wrong parameter order
- Agents need multiple attempts to learn
- Complex tools harder to figure out

### Pessimistic (30-40%):
- Parameter obfuscation is highly disruptive
- Agents struggle without semantic param names
- Many errors before figuring out mappings

## Implementation Details

### Files Modified:
1. `/src/tau2/domains/airline/environment.py`
   - `ObfuscatedTool` class wraps tools
   - `PARAM_OBFUSCATION` mapping dictionary
   - Three modes in `get_tools()`:
     - `AIRLINE_OBFUSCATE_PARAMS=1`: Parameter-only
     - `AIRLINE_VAGUE_DOCSTRINGS=1`: Hybrid
     - `AIRLINE_VAGUE_PERCENTAGE=X`: Legacy

2. `/src/tau2/utils/display.py`
   - Shows "Obfuscation Mode: Parameter names only"

### How ObfuscatedTool Works:
```python
class ObfuscatedTool:
    def __init__(self, tool, param_mapping):
        self._tool = tool
        self._param_mapping = param_mapping  # {real_name: obfuscated_name}
        self._reverse_mapping = {v: k for k, v in param_mapping.items()}
    
    @property
    def openai_schema(self):
        """Returns schema with obfuscated param names to agent"""
        schema = self._tool.openai_schema.copy()
        # Rename all parameters in properties
        # Rename in required fields
        return schema
    
    def __call__(self, **kwargs):
        """Translates obfuscated names back before calling real tool"""
        real_kwargs = {
            self._reverse_mapping.get(k, k): v 
            for k, v in kwargs.items()
        }
        return self._tool(**real_kwargs)
```

## Metrics to Track

1. **First Call Success Rate**: Does agent get params right on first try?
2. **Errors Per Tool**: How many failed attempts before success?
3. **Learning Curve**: Does agent learn mapping and reuse it?
4. **Tool Abandonment**: Does agent give up on complex tools?
5. **Strategy Types**: What strategies do successful agents use?

## Key Research Questions

1. **How much do parameter names matter?**
   - If success rate drops significantly → Param names are critical
   - If stays high → Agents can infer from context

2. **Can agents learn parameter mappings?**
   - Do they remember `beta=origin` across tool calls?
   - Or do they rediscover each time?

3. **Which tools are most affected?**
   - Simple tools (3 params) vs complex (10+ params)
   - Read operations vs write operations

4. **Is trial-and-error viable?**
   - Can agents recover from wrong parameter orders?
   - Or do errors cascade?

## Next Steps

1. ✅ Run tests with parameter-only obfuscation
2. ⏳ Compare with baseline (no obfuscation)
3. ⏳ Compare with hybrid (descriptions + params)
4. ⏳ Analyze which approach is most disruptive
5. ⏳ Determine if param names > descriptions for agent performance

## Testing Commands

### Baseline:
```bash
tau2 run --domain airline --agent-llm MODEL --num-tasks 5
```

### Parameter-Only Obfuscation:
```bash
export AIRLINE_OBFUSCATE_PARAMS=1
tau2 run --domain airline --agent-llm MODEL --num-tasks 5
```

### Hybrid (Descriptions + Params):
```bash
export AIRLINE_VAGUE_DOCSTRINGS=1
tau2 run --domain airline --agent-llm MODEL --num-tasks 5
```

### View Results:
```bash
tau2 view --last
```

## Expected Outcome

This approach will reveal whether **parameter semantic naming** is the primary signal agents use, or if they can operate effectively with positional/type-based reasoning alone.

**My Prediction**: 50-60% success rate - parameter names matter more than descriptions, but smart agents can still figure things out through inference and testing.
