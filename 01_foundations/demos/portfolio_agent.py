"""
Portfolio-Analysis Agent Demo (Module 1)
----------------------------------------
Demonstrates Section 1.1 worked example from Context Engineering curriculum:
- Tool definitions: read_local_file, get_stock_data, execute_python
- Multi-turn interaction tracking context accumulation and token bloat (prompt_eval_count)
"""

import json
import io
import sys
import contextlib

# Mock local portfolio dataset (portfolio.csv)
MOCK_PORTFOLIO_CSV = """symbol,shares,purchase_price
NVDA,50,450.00
AAPL,100,175.50
MSFT,30,330.00
"""

# Mock stock market API data
MOCK_STOCK_PRICES = {
    "NVDA": {"current_price": 120.00, "currency": "USD", "status": "active"},
    "AAPL": {"current_price": 225.00, "currency": "USD", "status": "active"},
    "MSFT": {"current_price": 420.00, "currency": "USD", "status": "active"}
}

# --- TOOL IMPLEMENTATIONS ---

def read_local_file(filename: str) -> str:
    """Reads a local CSV file containing portfolio holdings."""
    if filename == "portfolio.csv":
        return MOCK_PORTFOLIO_CSV
    return f"Error: File '{filename}' not found."

def get_stock_data(symbol: str) -> str:
    """Fetches stock market price data for a given ticker symbol."""
    symbol_upper = symbol.upper()
    if symbol_upper in MOCK_STOCK_PRICES:
        return json.dumps(MOCK_STOCK_PRICES[symbol_upper])
    return json.dumps({"error": f"Symbol '{symbol}' not found"})

def execute_python(code: str) -> str:
    """Executes Python code in an isolated environment and captures stdout."""
    output_buffer = io.StringIO()
    try:
        with contextlib.redirect_stdout(output_buffer):
            exec_globals = {"json": json}
            exec(code, exec_globals)
        return output_buffer.getvalue().strip() or "Code executed successfully with no output."
    except Exception as e:
        return f"Execution Error: {str(e)}"

# --- TOOL SCHEMAS (Context Component #4) ---

TOOL_SCHEMAS = [
    {
        "name": "read_local_file",
        "description": "Reads a local file such as portfolio.csv.",
        "parameters": {
            "type": "object",
            "properties": {"filename": {"type": "string", "description": "Name of the file"}},
            "required": ["filename"]
        }
    },
    {
        "name": "get_stock_data",
        "description": "Fetches current stock market price for a given ticker symbol.",
        "parameters": {
            "type": "object",
            "properties": {"symbol": {"type": "string", "description": "Stock ticker symbol (e.g. NVDA)"}},
            "required": ["symbol"]
        }
    },
    {
        "name": "execute_python",
        "description": "Executes Python code for mathematical calculations or data processing.",
        "parameters": {
            "type": "object",
            "properties": {"code": {"type": "string", "description": "Python code string to execute"}},
            "required": ["code"]
        }
    }
]

SYSTEM_INSTRUCTION = (
    "You are an expert Financial Portfolio Agent. Use available tools to read "
    "portfolio files, fetch stock prices, and execute Python code for calculations."
)

def simple_token_counter(obj) -> int:
    """Approximates token count by word/punctuation chunking for logging overhead."""
    text = json.dumps(obj) if not isinstance(obj, str) else obj
    return len(text.split())

class PortfolioAgentTracker:
    def __init__(self):
        self.system_instruction = SYSTEM_INSTRUCTION
        self.tool_schemas = TOOL_SCHEMAS
        self.history = []

    def log_context_footprint(self, turn_name: str, new_user_prompt: str):
        full_context = {
            "system_instruction": self.system_instruction,
            "tool_schemas": self.tool_schemas,
            "history": self.history,
            "current_prompt": new_user_prompt
        }
        approx_tokens = int(simple_token_counter(full_context) * 1.3)
        print(f"\n--- [CONTEXT TRACKER] {turn_name} ---")
        print(f"System Instruction Overhead: ~{int(simple_token_counter(self.system_instruction)*1.3)} tokens")
        print(f"Tool Schemas Overhead (3 tools): ~{int(simple_token_counter(self.tool_schemas)*1.3)} tokens")
        print(f"Message History Turns: {len(self.history)}")
        print(f"Total Cumulative Context Footprint (prompt_eval_count): ~{approx_tokens} tokens")
        print("-" * 50)

    def run_demo_simulation(self):
        print("Starting Portfolio-Analysis Agent Context Accumulation Simulation...\n")

        # Turn 1: Check portfolio and NVDA shares
        prompt_1 = "Check my portfolio, see how my NVDA shares are doing, and calculate my unrealized profit."
        self.log_context_footprint("Turn 1 (Before Execution)", prompt_1)

        # Simulate Tool Execution for Turn 1
        res_file = read_local_file("portfolio.csv")
        res_stock = get_stock_data("NVDA")
        py_code = (
            "holdings_nvda = 50\n"
            "buy_price = 450.00\n"
            "curr_price = 120.00\n"
            "cost = holdings_nvda * buy_price\n"
            "value = holdings_nvda * curr_price\n"
            "profit = value - cost\n"
            "print(f'NVDA Cost: ${cost}, Current Value: ${value}, Profit: ${profit}')"
        )
        res_py = execute_python(py_code)

        # Append Turn 1 to History
        self.history.append({"role": "user", "content": prompt_1})
        self.history.append({
            "role": "assistant",
            "tool_calls": [
                {"tool": "read_local_file", "output": res_file},
                {"tool": "get_stock_data", "output": res_stock},
                {"tool": "execute_python", "output": res_py}
            ],
            "content": f"NVDA Analysis Complete: {res_py}"
        })

        # Turn 2: Follow-up query asking to do the same for remaining shares
        prompt_2 = "Do the same for AAPL and MSFT... yes, do the rest, and plot a comparison."
        self.log_context_footprint("Turn 2 (Follow-up Query)", prompt_2)

if __name__ == "__main__":
    agent = PortfolioAgentTracker()
    agent.run_demo_simulation()
