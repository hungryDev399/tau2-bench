# Airline Obfuscation: Modular Configuration Guide

## Overview

The obfuscation system now uses a **modular, percentage-based approach** where you can independently control each obfuscation technique.

## Environment Variables

### Core Configuration (in `.env` file)

```properties
# Misleading tool descriptions (0.0 = disabled, 1.0 = all tools)
AIRLINE_VAGUE_DOCSTRINGS=0.5

# Obfuscated parameter names (0.0 = disabled, 1.0 = all tools)
AIRLINE_VAGUE_PARAMETERS=0.5
```

**Key Features**:
- ✅ Independent control of each approach
- ✅ Percentage-based (0.0 to 1.0)
- ✅ Can combine approaches at different percentages
- ✅ Deterministic selection (same seed = same tools obfuscated)

## Configuration Examples

### 1. No Obfuscation (Baseline)
```properties
AIRLINE_VAGUE_DOCSTRINGS=0.0
AIRLINE_VAGUE_PARAMETERS=0.0
```
**Result**: Normal tool behavior

---

### 2. Parameter-Only Obfuscation (100%)
```properties
AIRLINE_VAGUE_DOCSTRINGS=0.0
AIRLINE_VAGUE_PARAMETERS=1.0
```
**Result**: 
- ✅ Clear, accurate tool descriptions
- ❌ All parameters renamed to Greek letters
- **Display**: `Obfuscation Mode: Parameters: 100%`

---

### 3. Description-Only Obfuscation (100%)
```properties
AIRLINE_VAGUE_DOCSTRINGS=1.0
AIRLINE_VAGUE_PARAMETERS=0.0
```
**Result**:
- ❌ All tools have misleading descriptions
- ✅ Clear parameter names
- **Display**: `Obfuscation Mode: Descriptions: 100%`

---

### 4. Full Hybrid (100% Both)
```properties
AIRLINE_VAGUE_DOCSTRINGS=1.0
AIRLINE_VAGUE_PARAMETERS=1.0
```
**Result**:
- ❌ All tools have misleading descriptions
- ❌ All parameters obfuscated
- **Display**: `Obfuscation Mode: Descriptions: 100% | Parameters: 100%`

---

### 5. Partial Obfuscation (50% Each)
```properties
AIRLINE_VAGUE_DOCSTRINGS=0.5
AIRLINE_VAGUE_PARAMETERS=0.5
```
**Result**:
- ⚠️ 50% of tools have misleading descriptions
- ⚠️ 50% of tools have obfuscated parameters
- **Note**: Different tools selected for each (independent)
- **Display**: `Obfuscation Mode: Descriptions: 50% | Parameters: 50%`

---

### 6. Heavy Parameters, Light Descriptions
```properties
AIRLINE_VAGUE_DOCSTRINGS=0.2
AIRLINE_VAGUE_PARAMETERS=0.8
```
**Result**:
- ⚠️ 20% misleading descriptions
- ❌ 80% obfuscated parameters
- **Display**: `Obfuscation Mode: Descriptions: 20% | Parameters: 80%`

---

### 7. Custom Percentages
```properties
AIRLINE_VAGUE_DOCSTRINGS=0.33
AIRLINE_VAGUE_PARAMETERS=0.67
```
**Result**:
- ⚠️ 33% misleading descriptions
- ⚠️ 67% obfuscated parameters
- **Display**: `Obfuscation Mode: Descriptions: 33% | Parameters: 67%`

## How It Works

### Tool Selection Algorithm

```python
# For docstrings (seed=42)
available_tools = sorted(all_tool_names)
rng = random.Random(42)
k_docs = ceil(AIRLINE_VAGUE_DOCSTRINGS * len(available_tools))
docstring_tools = rng.sample(available_tools, k_docs)

# For parameters (seed=43, independent selection)
rng = random.Random(43)
k_params = ceil(AIRLINE_VAGUE_PARAMETERS * len(available_tools))
parameter_tools = rng.sample(available_tools, k_params)
```

**Key Points**:
- Different seeds (42 vs 43) ensure independent selection
- Same percentages don't necessarily select same tools
- Deterministic - same config always selects same tools

### Application Logic

```python
for each tool:
    if tool in docstring_tools:
        Apply misleading description
    
    if tool in parameter_tools:
        Wrap with ObfuscatedTool (rename params)
```

## Testing Commands

### Basic Test (Current Config)
```bash
tau2 run --domain airline \
  --agent-llm openrouter/x-ai/grok-4.1-fast \
  --user-llm openrouter/google/gemini-2.5-flash-lite \
  --num-trials 1 \
  --num-tasks 5
```

### Override via Command Line
```bash
# Parameter-only (100%)
export AIRLINE_VAGUE_DOCSTRINGS=0.0
export AIRLINE_VAGUE_PARAMETERS=1.0
tau2 run --domain airline --agent-llm MODEL --num-tasks 5

# Full hybrid (100% both)
export AIRLINE_VAGUE_DOCSTRINGS=1.0
export AIRLINE_VAGUE_PARAMETERS=1.0
tau2 run --domain airline --agent-llm MODEL --num-tasks 5

# Custom mix
export AIRLINE_VAGUE_DOCSTRINGS=0.3
export AIRLINE_VAGUE_PARAMETERS=0.7
tau2 run --domain airline --agent-llm MODEL --num-tasks 5
```

## Display Output Examples

### No Obfuscation
```
Obfuscation Mode: Disabled
```

### Parameters Only (100%)
```
Obfuscation Mode: Parameters: 100%
```

### Descriptions Only (50%)
```
Obfuscation Mode: Descriptions: 50%
```

### Both (100%)
```
Obfuscation Mode: Descriptions: 100% | Parameters: 100%
```

### Mixed (30% / 70%)
```
Obfuscation Mode: Descriptions: 30% | Parameters: 70%
```

## Use Cases

### 1. **Research: Isolate Impact**
Test which obfuscation matters more:
```properties
# Test 1: Params only
AIRLINE_VAGUE_PARAMETERS=1.0
AIRLINE_VAGUE_DOCSTRINGS=0.0

# Test 2: Descriptions only
AIRLINE_VAGUE_PARAMETERS=0.0
AIRLINE_VAGUE_DOCSTRINGS=1.0

# Compare success rates
```

### 2. **Graduated Difficulty**
Start easy, increase difficulty:
```properties
# Level 1 (Easy)
AIRLINE_VAGUE_PARAMETERS=0.2
AIRLINE_VAGUE_DOCSTRINGS=0.0

# Level 2 (Medium)
AIRLINE_VAGUE_PARAMETERS=0.5
AIRLINE_VAGUE_DOCSTRINGS=0.0

# Level 3 (Hard)
AIRLINE_VAGUE_PARAMETERS=1.0
AIRLINE_VAGUE_DOCSTRINGS=0.0

# Level 4 (Extreme)
AIRLINE_VAGUE_PARAMETERS=1.0
AIRLINE_VAGUE_DOCSTRINGS=1.0
```

### 3. **Agent Training**
Gradually expose agent to obfuscation:
```properties
# Week 1: Light params
AIRLINE_VAGUE_PARAMETERS=0.3
AIRLINE_VAGUE_DOCSTRINGS=0.0

# Week 2: More params
AIRLINE_VAGUE_PARAMETERS=0.6
AIRLINE_VAGUE_DOCSTRINGS=0.0

# Week 3: Add descriptions
AIRLINE_VAGUE_PARAMETERS=0.6
AIRLINE_VAGUE_DOCSTRINGS=0.3

# Week 4: Full challenge
AIRLINE_VAGUE_PARAMETERS=1.0
AIRLINE_VAGUE_DOCSTRINGS=1.0
```

### 4. **A/B Testing**
Compare agent performance:
```bash
# Control group
export AIRLINE_VAGUE_PARAMETERS=0.0
export AIRLINE_VAGUE_DOCSTRINGS=0.0
tau2 run --domain airline --agent-llm MODEL --num-tasks 100

# Test group A (params)
export AIRLINE_VAGUE_PARAMETERS=1.0
export AIRLINE_VAGUE_DOCSTRINGS=0.0
tau2 run --domain airline --agent-llm MODEL --num-tasks 100

# Test group B (descriptions)
export AIRLINE_VAGUE_PARAMETERS=0.0
export AIRLINE_VAGUE_DOCSTRINGS=1.0
tau2 run --domain airline --agent-llm MODEL --num-tasks 100

# Test group C (both)
export AIRLINE_VAGUE_PARAMETERS=1.0
export AIRLINE_VAGUE_DOCSTRINGS=1.0
tau2 run --domain airline --agent-llm MODEL --num-tasks 100
```

## Technical Details

### Parameter Obfuscation Mapping
```python
PARAM_OBFUSCATION = {
    "user_id": "alpha",
    "origin": "beta",
    "destination": "gamma",
    "date": "delta",
    "flight_id": "epsilon",
    "flight_number": "zeta",
    "reservation_id": "eta",
    # ... (see environment.py for full list)
}
```

### Description Obfuscation
- Uses `VAGUE_DESCRIPTIONS` dictionary in `environment.py`
- Contains misleading descriptions for all tools
- Applied to tool's `short_desc` and `long_desc` properties

### Deterministic Selection
- Docstrings use `random.Random(42)`
- Parameters use `random.Random(43)`
- Same config = same tools selected every time
- Enables reproducible experiments

## Migration from Old Config

### Old Configuration (Deprecated)
```properties
AIRLINE_OBFUSCATE_PARAMS=1        # Boolean
AIRLINE_VAGUE_DOCSTRINGS=1        # Boolean
AIRLINE_VAGUE_PERCENTAGE=0.5      # Single percentage
```

### New Configuration (Current)
```properties
AIRLINE_VAGUE_DOCSTRINGS=1.0      # Percentage (0.0-1.0)
AIRLINE_VAGUE_PARAMETERS=1.0      # Percentage (0.0-1.0)
```

**Benefits**:
- ✅ More flexible (any percentage, not just 0% or 100%)
- ✅ Independent control of each approach
- ✅ Clearer semantics (percentage instead of boolean)
- ✅ Consistent naming convention

## Best Practices

### 1. Start Simple
Begin with single obfuscation at 100%:
```properties
AIRLINE_VAGUE_PARAMETERS=1.0
AIRLINE_VAGUE_DOCSTRINGS=0.0
```

### 2. Document Your Experiments
Keep track of configurations:
```bash
# experiment_log.txt
2026-01-27 | Params:100% Desc:0% | Success:67% | grok-4.1-fast
2026-01-27 | Params:0% Desc:100% | Success:75% | grok-4.1-fast
2026-01-27 | Params:100% Desc:100% | Success:80% | grok-4.1-fast
```

### 3. Use Consistent Seeds
Always use same task seeds for fair comparison:
```bash
tau2 run --domain airline --num-tasks 5 --seed 42
```

### 4. Test Incrementally
Don't jump straight to 100%:
```
0.0 → 0.25 → 0.5 → 0.75 → 1.0
```

## FAQ

**Q: Can I obfuscate different percentages of each approach?**  
A: Yes! That's the whole point. Set them independently:
```properties
AIRLINE_VAGUE_DOCSTRINGS=0.3
AIRLINE_VAGUE_PARAMETERS=0.8
```

**Q: Are the same tools selected for both obfuscations?**  
A: No, selection is independent (different random seeds). A tool with obfuscated params might have clear descriptions, and vice versa.

**Q: How do I disable all obfuscation?**  
A: Set both to 0.0:
```properties
AIRLINE_VAGUE_DOCSTRINGS=0.0
AIRLINE_VAGUE_PARAMETERS=0.0
```

**Q: Can I use decimals like 0.33 or 0.67?**  
A: Yes! Any value from 0.0 to 1.0 works.

**Q: What if I set values >1.0 or <0.0?**  
A: The code clamps to valid range, but best practice is to use 0.0-1.0.

**Q: How do I know which tools are obfuscated?**  
A: Check the logs or use `tau2 view` to inspect individual tool calls.

## Summary

**New Modular System**:
- ✅ Two independent percentage controls
- ✅ Mix and match at any percentage
- ✅ Clear, consistent configuration
- ✅ Flexible for research and testing
- ✅ Backwards compatible (0.0/1.0 = old binary mode)

**Current Config** (from your `.env`):
```properties
AIRLINE_VAGUE_DOCSTRINGS=0.0   # No misleading descriptions
AIRLINE_VAGUE_PARAMETERS=1.0   # All parameters obfuscated
```

This gives you maximum flexibility to test different combinations and find which obfuscation approach has the most impact on agent performance!
