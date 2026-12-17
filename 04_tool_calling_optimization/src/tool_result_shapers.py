"""
Tool Result Shapers (Module 4)
-----------------------------
Implements Section 14 from Context Engineering curriculum:
- json_to_csv: Converts tabular JSON arrays into CSV string (~26% token savings)
- filter_tool_payload: Retains only explicitly requested fields (90–97% token savings)
- paginate_results: Slices large list outputs to fit context budget
"""

import json
import csv
import io
from typing import List, Dict, Any

def json_to_csv(data_list: List[Dict[str, Any]]) -> str:
    """Converts a list of dictionary records into a compact CSV string."""
    if not data_list or not isinstance(data_list, list):
        return json.dumps(data_list)
    
    # Extract keys from first item
    fieldnames = list(data_list[0].keys())
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    for row in data_list:
        writer.writerow(row)
    return output.getvalue().strip()

def filter_tool_payload(data: Any, keep_fields: List[str]) -> Any:
    """
    Prunes unneeded fields from API payloads.
    Yields 90-97% token savings on verbose REST responses.
    """
    if isinstance(data, dict):
        return {k: v for k, v in data.items() if k in keep_fields}
    elif isinstance(data, list):
        return [{k: v for k, v in item.items() if k in keep_fields} if isinstance(item, dict) else item for item in data]
    return data

def paginate_results(items: List[Any], page: int = 1, page_size: int = 5) -> Dict[str, Any]:
    """Paginates tool outputs to prevent context window flooding."""
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    page_items = items[start_idx:end_idx]
    return {
        "page": page,
        "page_size": page_size,
        "total_items": len(items),
        "total_pages": (len(items) + page_size - 1) // page_size,
        "items": page_items
    }
