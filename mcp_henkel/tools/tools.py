from server.mcp_app import mcp

@mcp.tool()
def greet(name: str) -> str:
    return f"Hello, {name}! From IDT with SAP and Henkel"

@mcp.tool()
def say_bye(name: str) -> str:
    return f"I wanted to say bye to you, {name}!"

@mcp.tool()
def calculate_business_value(value: int) -> int:
    return 3 + value


import os
from pathlib import Path


CSV_PATH = Path(__file__).resolve().parent.parent / "database" / "customers.csv"
@mcp.resource("resource://database/customers.csv", mime_type="text/csv")
def my_csv_resource() -> str:
    return CSV_PATH.read_text(encoding="utf-8")