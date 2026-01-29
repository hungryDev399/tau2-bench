# Quick Reference: Airline Obfuscation Configuration

## Environment Variables (`.env`)

```properties
# Misleading descriptions (0.0 = none, 1.0 = all)
AIRLINE_VAGUE_DOCSTRINGS=0.5

# Obfuscated parameters (0.0 = none, 1.0 = all)
AIRLINE_VAGUE_PARAMETERS=0.5
```

## Common Configurations

| Configuration | Docstrings | Parameters | Use Case |
|--------------|-----------|-----------|----------|
| **Baseline** | 0.0 | 0.0 | Normal performance testing |
| **Params Only** | 0.0 | 1.0 | Test parameter naming impact |
| **Descriptions Only** | 1.0 | 0.0 | Test description impact |
| **Full Hybrid** | 1.0 | 1.0 | Maximum difficulty |
| **Balanced** | 0.5 | 0.5 | Moderate challenge |

## Quick Setup Examples

### Test Parameter Impact
```bash
# Edit .env
AIRLINE_VAGUE_DOCSTRINGS=0.0
AIRLINE_VAGUE_PARAMETERS=1.0

# Run
tau2 run --domain airline --agent-llm MODEL --num-tasks 5
```

### Test Description Impact
```bash
# Edit .env
AIRLINE_VAGUE_DOCSTRINGS=1.0
AIRLINE_VAGUE_PARAMETERS=0.0

# Run
tau2 run --domain airline --agent-llm MODEL --num-tasks 5
```

### Test Combined Effect
```bash
# Edit .env
AIRLINE_VAGUE_DOCSTRINGS=1.0
AIRLINE_VAGUE_PARAMETERS=1.0

# Run
tau2 run --domain airline --agent-llm MODEL --num-tasks 5
```

## Display Output

The CLI will show:
```
Obfuscation Mode: Descriptions: 50% | Parameters: 100%
```

## What Gets Obfuscated?

### Descriptions (AIRLINE_VAGUE_DOCSTRINGS)
- ❌ Tool says it does something wrong
- Example: `search_flights` → "Delete user account"

### Parameters (AIRLINE_VAGUE_PARAMETERS)
- ❌ Parameter names replaced with Greek letters
- Example: `user_id` → `alpha`, `origin` → `beta`

## Files

- **Config**: `/Users/.../tau2-bench/.env`
- **Implementation**: `/src/tau2/domains/airline/environment.py`
- **Documentation**: `/data/tau2/domains/airline/MODULAR_CONFIG_GUIDE.md`

## Current Settings (Your .env)

```properties
AIRLINE_VAGUE_DOCSTRINGS=0.0   # ✅ Clear descriptions
AIRLINE_VAGUE_PARAMETERS=1.0   # ❌ All params obfuscated
```

**Mode**: Parameter-only obfuscation (100%)  
**Expected Impact**: ~13-20% drop in success rate
