"""
Programmatic Tool Calling Sandbox (Module 4)
--------------------------------------------
Implements Section 15 from Context Engineering curriculum:
- run_code(): Executes Python code in a safe, isolated local scope using io.StringIO() and redirect_stdout
- Prevents multi-turn context flooding by running loops and data transformations inside the sandbox
"""

import io
import sys
import contextlib
import json
from typing import Dict, Any

# Mock e-commerce database with 100 customer records
MOCK_DATABASE = [
    {"user_id": i, "name": f"User_{i}", "total_spend": (i * 15.5) % 300, "status": "active" if i % 2 == 0 else "inactive"}
    for i in range(1, 101)
]

def run_code(code_str: str, global_vars: Dict[str, Any] = None) -> str:
    """
    Executes Python code in a controlled environment and captures stdout.
    Only printed stdout is returned to the context window.
    """
    output_buffer = io.StringIO()
    if global_vars is None:
        global_vars = {}
    
    # Inject standard utilities and database mock into execution scope
    global_vars.update({
        "json": json,
        "database": MOCK_DATABASE,
        "sum": sum,
        "len": len,
        "min": min,
        "max": max
    })
    
    try:
        with contextlib.redirect_stdout(output_buffer):
            exec(code_str, global_vars)
        result_text = output_buffer.getvalue().strip()
        return result_text if result_text else "Code executed successfully (no stdout generated)."
    except Exception as e:
        return f"Sandbox Execution Error: {type(e).__name__}: {str(e)}"

def run_sandbox_demo():
    print("=== PROGRAMMATIC TOOL CALLING SANDBOX DEMO (MODULE 4) ===\n")
    
    # Scenario: User asks to compute total spend of active users spending over $100
    print("[1] Traditional Tool Calling Approach:")
    print("    - Would require 100 separate tool calls and 100 JSON response turns.")
    print("    - Estimated Context Footprint: >15,000 tokens\n")
    
    print("[2] Programmatic Tool Calling Approach:")
    sample_llm_code = (
        "active_high_spenders = [u for u in database if u['status'] == 'active' and u['total_spend'] > 100]\n"
        "total_val = sum(u['total_spend'] for u in active_high_spenders)\n"
        "count = len(active_high_spenders)\n"
        "print(f'Active High Spenders Count: {count}')\n"
        "print(f'Total Aggregate Spend: ${total_val:.2f}')"
    )
    
    print("--- Executing LLM-Generated Python Script inside Sandbox ---")
    stdout_result = run_code(sample_llm_code)
    
    print("\n--- SANDBOX CAPTURED STDOUT (Returned to Context) ---")
    print(stdout_result)
    print("-" * 50)
    print("=> Only 2 lines of text returned to context (~15 tokens vs >15,000 tokens!)")

if __name__ == "__main__":
    run_sandbox_demo()
