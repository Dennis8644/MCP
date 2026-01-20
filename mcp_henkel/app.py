from mcp_henkel.server.mcp_server import mcp
from mcp_henkel.config.config import HOST, PORT, TRANSPORT
import mcp_henkel.tools.tools
import mcp_henkel.tools.csv_tool
import mcp_henkel.tools.ai_tools
import mcp_henkel.resources.resources

if __name__ == "__main__":
    if TRANSPORT == "streamable-http":
        # Cloud / CF / HTTP
        mcp.run(transport="streamable-http", host=HOST, port=PORT)
    else:
        # MCP CLI / local dev
        mcp.run(transport="stdio")
