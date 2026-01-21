from fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import PlainTextResponse
from pathlib import Path

mcp = FastMCP("idt-henkel-tum-mcp-server")

# CSV database path
CSV_PATH = Path(__file__).resolve().parent.parent / "database"


@mcp.custom_route("/csv/{filename}", methods=["GET", "OPTIONS"])
async def get_csv_file(request: Request) -> PlainTextResponse:
    """
    HTTP GET endpoint to retrieve CSV files directly.
    Access via: /csv/{filename} (without .csv extension)
    Example: /csv/open_customer_data
    """
    # Handle CORS preflight
    if request.method == "OPTIONS":
        return PlainTextResponse(
            "",
            headers={
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, OPTIONS",
                "Access-Control-Allow-Headers": "*",
            }
        )
    
    filename = request.path_params.get("filename", "")
    csv_file = CSV_PATH / f"{filename}.csv"
    
    if not csv_file.exists():
        return PlainTextResponse(
            f"File not found: {filename}.csv",
            status_code=404,
            headers={"Access-Control-Allow-Origin": "*"}
        )
    
    content = csv_file.read_text(encoding="utf-8")
    return PlainTextResponse(
        content,
        media_type="text/csv",
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, OPTIONS",
            "Access-Control-Allow-Headers": "*",
        }
    )