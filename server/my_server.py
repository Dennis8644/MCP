import os
from pathlib import Path

from mcp.server.auth.provider import AccessToken, TokenVerifier
from mcp.server.auth.settings import AuthSettings
from pydantic import AnyHttpUrl
from mcp.server.fastmcp import FastMCP

BASE_URL = os.environ["PUBLIC_BASE_URL"]
port = int(os.environ["PORT"])
host = os.environ["HOST"]
CSV_PATH = Path(__file__).parent / "database" / "customers.csv"


class SimpleTokenVerifier(TokenVerifier):
    async def verify_token(self, token: str) -> AccessToken | None:
        print("Incoming token:", repr(token))
        if token == os.environ["MCP_AUTH_TOKEN"]:
            print("Token verified")
            return AccessToken(
                token=token,
                client_id="Henkel-Consumer",
                scopes=["read", "write"],
                expires_at=None,
                resource=BASE_URL + "/mcp/"
            )
        print("Token not verified")
        return None

mcp = FastMCP(
        "idt-henkel-tum-mcp-server",
        host=host,
        port=port,
        token_verifier=SimpleTokenVerifier(),
        auth=AuthSettings(
            issuer_url=AnyHttpUrl(BASE_URL),
            resource_server_url=AnyHttpUrl(f"{BASE_URL}/mcp/")        ),
    )

@mcp.tool()
def greet(name: str) -> str:
    return f"Hello, {name}!"

@mcp.tool()
def say_bye(name: str) -> str:
    return f"I wanted to say bye to you, {name}!"

@mcp.tool()
def calc(value: int) -> int:
    return 3 + value

@mcp.resource("resource://database/customers.csv", mime_type="text/csv")
def my_csv_resource() -> str:
    return CSV_PATH.read_text(encoding="utf-8")


if __name__ == "__main__":
    transport = os.environ.get("TRANSPORT")
    mcp.run(transport=transport)
