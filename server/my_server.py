import os
from pathlib import Path
from fastmcp import FastMCP

BASE_URL = os.environ["PUBLIC_BASE_URL"]
port = int(os.environ["PORT"])
host = os.environ["HOST"]
CSV_PATH = Path(__file__).parent / "database" / "customers.csv"

mcp = FastMCP("idt-henkel-tum-mcp-server")



@mcp.tool()
def greet(name: str) -> str:
    return f"Hello, {name}! From IDT with SAP and Henkel"

@mcp.tool()
def say_bye(name: str) -> str:
    return f"I wanted to say bye to you, {name}!"

@mcp.tool()
def calculate_business_value(value: int) -> int:
    return 3 + value

@mcp.resource("resource://database/customers.csv", mime_type="text/csv")
def my_csv_resource() -> str:
    return CSV_PATH.read_text(encoding="utf-8")


if __name__ == "__main__":
    transport = os.environ.get("TRANSPORT")
    mcp.run(transport=transport,host=host,port=port)
