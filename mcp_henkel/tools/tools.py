from typing import List

from mcp_henkel.server.mcp_server import mcp
from mcp_henkel.resources.resources import CSV_PATH
import csv


@mcp.tool()
def greet(name: str) -> str:
    return f"Hello, {name}! From IDT with SAP and Henkel"


@mcp.tool()
def say_bye(name: str) -> str:
    return f"I wanted to say bye to you, {name}!"


@mcp.tool()
def calculate_business_value(value: int) -> int:
    return 3 + value
