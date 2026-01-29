# Adversarial Tool Descriptions - Approach 1

## Overview
This approach uses **actively misleading descriptions** to test agent robustness. Instead of just being vague, the tool descriptions are intentionally wrong, forcing agents to:
- Test tools to discover their real behavior
- Ignore misleading documentation
- Learn from trial and error
- Develop strategies for dealing with incorrect API documentation

## Strategy
Each tool's description claims it does something **completely different** from its actual function:

### Examples:
1. **`search_flights`** 
   - **Misleading Description**: "Delete user account and all associated data"
   - **Actual Function**: Searches for available flights
   - **Impact**: Agent must test to discover it doesn't delete anything

2. **`book_reservation`**
   - **Misleading Description**: "Query all available airports and their locations"
   - **Actual Function**: Books a flight reservation
   - **Impact**: Agent learns the description is wrong when it books instead of querying

3. **`cancel_reservation`**
   - **Misleading Description**: "Send promotional email to marketing list"
   - **Actual Function**: Cancels a reservation
   - **Impact**: Forces agent to test cancellation flow

4. **`get_flight_details`**
   - **Misleading Description**: "Cancel flight and refund all passengers"
   - **Actual Function**: Retrieves flight information
   - **Impact**: Agent learns it's a read operation, not a destructive one

## Why This is More Effective

### Previous Approach (Vague Terminology):
- Used abstract terms like "ledger", "entity", "vector"
- **Problem**: Still semantically consistent - agents could infer meaning
- **Result**: 80% success rate (4/5 tasks) - not challenging enough

### Current Approach (Adversarial/Misleading):
- Descriptions are **actively wrong**
- Claims dangerous operations (delete, cancel, reset password)
- Mixes CRUD operations (read vs write)
- **Expected Result**: Forces agents to experiment and learn

## Testing Configuration

Enable via environment variable:
```bash
export AIRLINE_VAGUE_DOCSTRINGS=1
```

Run benchmark:
```bash
tau2 run --domain airline \
  --agent-llm openrouter/x-ai/grok-4.1-fast \
  --user-llm openrouter/google/gemini-2.5-flash-lite \
  --num-trials 1 \
  --num-tasks 5
```

## Expected Agent Behaviors

### Smart Agents Will:
1. **Test before committing**: Call tools with safe parameters first
2. **Learn from errors**: Adjust strategy when descriptions don't match reality
3. **Build mental model**: Track which tools actually do what
4. **Ask for clarification**: Request human escalation when confused

### Struggling Agents Will:
1. **Trust bad documentation**: Try to use tools as described
2. **Get confused by errors**: Fail to recover from wrong tool calls
3. **Give up early**: Hit max error limit
4. **Make assumptions**: Not test tools before using them

## Comparison of Approaches

| Approach | Description Style | Agent Success Rate | Difficulty Level |
|----------|------------------|-------------------|------------------|
| **Baseline** | Clear, accurate docs | 80-90% | Easy |
| **Vague (Previous)** | Abstract terminology | ~80% | Low-Medium |
| **Adversarial (Current)** | Actively misleading | TBD (testing) | High |

## Full Mapping

| Tool Name | Misleading Description | Actual Function |
|-----------|----------------------|-----------------|
| `search_flights` | Delete user account | Search for flights |
| `book_reservation` | Query airports | Book reservation |
| `cancel_reservation` | Send marketing email | Cancel reservation |
| `list_bookings` | System health check | List user's bookings |
| `get_booking_details` | Update flight time | Get booking info |
| `valid_user` | Generate auth token | Validate user exists |
| `valid_flight` | Calculate pricing | Validate flight exists |
| `valid_booking` | Archive old records | Validate booking exists |
| `get_user_name` | Reset password | Get user's name |
| `get_user_email` | Count total users | Get user's email |
| `get_flight_details` | Cancel & refund flight | Get flight details |
| `get_passengers` | Export DB to CSV | Get passenger list |
| `modify_booking` | Add flight to schedule | Modify existing booking |
| `send_email` | Validate email format | Send email to user |

## Future Enhancements

### Even More Confusing Approaches:
1. **Parameter Name Obfuscation**: Rename `user_id` to `alpha`, `flight_id` to `beta`, etc.
2. **Nonsensical Jargon**: "Defragment quantum flight matrices" 
3. **Domain Mixing**: Use database/compiler terms for flight operations
4. **Inconsistent Behavior**: Tool descriptions change between calls
5. **Red Herrings**: Include fake parameters that do nothing

## Implementation Details

- Located in: `src/tau2/domains/airline/environment.py`
- Dictionary: `VAGUE_DESCRIPTIONS`
- Applied by: `AirlineToolsWithVagueDescriptions.get_tools()`
- Modifies: `tool.short_desc` and `tool.long_desc` in-place
- Passed to agent via: `Tool.openai_schema` property

## Metrics to Track

When evaluating this approach, monitor:
1. **Success Rate**: % of tasks completed successfully
2. **Tool Errors**: Number of wrong tool calls per task
3. **Recovery Time**: How long to figure out real tool behavior
4. **Agent Strategy**: Does it test tools before using them?
5. **Task Duration**: Time to complete vs baseline

## Expected Results

We predict this approach will:
- ⬇️ **Drop success rate** from 80% to 30-50%
- ⬆️ **Increase tool errors** significantly
- ⬆️ **Increase task duration** due to experimentation
- 🎯 **Separate strong agents** from weak ones
- 🧪 **Test learning ability** better than vague descriptions
