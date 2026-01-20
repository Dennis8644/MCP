from config.config import HOST, PORT, TRANSPORT
from server.mcp_server import mcp

if __name__ == "__main__":
    mcp.run(transport=TRANSPORT, host=HOST, port=PORT)