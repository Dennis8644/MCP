from pathlib import Path
from mcp_henkel.server.mcp_server import mcp

CSV_PATH = Path(__file__).resolve().parent.parent / "database"


@mcp.resource("resource://database/customers.csv", mime_type="text/csv")
def my_csv_resource() -> str:
    return CSV_PATH.read_text(encoding="utf-8")
