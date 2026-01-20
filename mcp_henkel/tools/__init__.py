from mcp,server.mcp_server import mcp

mcp.tool()
def greet(name: str) -> str:
    return f"Hello, {name}! From IDT with SAP and Henkel"

@mcp.tool()
def say_bye(name: str) -> str:
    return f"I wanted to say bye to you, {name}!"

@mcp.tool()
def calculate_business_value(value: int) -> int:
    return 3 + value

@mcp.resour