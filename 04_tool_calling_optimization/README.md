# Module 4: Effective Tool Calling & Optimization

## Overview
Tools introduce a **triple context penalty** into LLM applications:
1. **Tool Definitions Overhead**: Fixed cost of tool schemas injected into every turn prompt.
2. **Tool Call Invocations**: Model-emitted JSON arguments added to history.
3. **Tool Result Payloads**: Unpredictable, verbose API responses and database dumps flooding the context window.

This module implements four core optimization techniques to eliminate tool bloat:
- **Effective Tool Design**: Explicit function descriptions, tight JSON schemas, and clear parameter descriptions.
- **Deferred Tool Loading**: Hybrid search (`0.6 * keyword + 0.4 * embedding`) that exposes only `search_tools` initially, loading full schemas on demand.
- **Tool Result Shaping**: Trimming API fields (90–97% savings) and converting tabular JSON to CSV format (~26% savings).
- **Programmatic Tool Calling**: Generating Python code to loop over data inside a sandbox rather than generating hundreds of LLM tool call turns.

---

## Key Optimization Strategies

### 1. Deferred Tool Loading
Instead of passing 50+ tool definitions on turn 1:
```
Turn 1 Context: [System Prompt] + [search_tools schema] + [User Query]
```
When the user asks for flight availability:
1. Model calls `search_tools(query="flight booking")`.
2. Host dynamically appends `book_flight` and `check_flights` schemas to active tools for subsequent turns.

### 2. Tool Result Shaping (JSON to CSV)
Raw API Output (Verbose JSON):
```json
[
  {"id": 101, "name": "Laptop", "price": 999.99, "category": "Electronics", "in_stock": true},
  {"id": 102, "name": "Mouse", "price": 25.50, "category": "Electronics", "in_stock": true}
]
```
Shaped CSV Output:
```csv
id,name,price,category,in_stock
101,Laptop,999.99,Electronics,True
102,Mouse,25.50,Electronics,True
```
*Token Savings*: **~26% reduction** for tabular arrays.

### 3. Programmatic Tool Calling
Instead of calling `get_user_order(user_id)` 50 times in 50 separate tool turns:
```python
# LLM generates single code block inside execution sandbox
orders = [get_user_order(i) for i in range(1, 51)]
total_spent = sum(o['total'] for o in orders if o['status'] == 'completed')
print(f"Total Completed Spend: ${total_spent:.2f}")
```
Returns **only the single printed output line** to context.
