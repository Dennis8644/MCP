from mcp_henkel.server.mcp_server import mcp
from typing import Any, Dict, List, Optional
import httpx
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

BASE = "https://henkel-pdf-poc.cfapps.us10-001.hana.ondemand.com"


def _parse_created_at(s: str) -> datetime:
    # "2026-01-14T03:58:44.257745Z" -> aware datetime
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


@mcp.tool()
def web_list_docs() -> Dict[str, Any]:
    """GET /doc/all -> {count, documents:[...]}"""
    url = f"{BASE}/doc/all"
    r = httpx.get(url, timeout=20)
    r.raise_for_status()
    return r.json()


@mcp.tool()
def web_get_latest_doc_meta() -> Dict[str, Any]:
    """
    Convenience: holt /doc/all und liefert das neueste Dokument-Meta zurück:
    {doc_id, filename, created_at, file_url}
    """
    data = web_list_docs()
    docs = data.get("documents", []) or []
    if not docs:
        raise ValueError("No documents found in /doc/all")

    # neuestes created_at
    latest = max(
        docs,
        key=lambda d: _parse_created_at(d.get("created_at", "1970-01-01T00:00:00Z")),
    )
    return latest


@mcp.tool()
def web_get_doc_text(doc_id: str) -> str:
    """GET /doc/{doc_id}/file/text -> plain text"""
    url = f"{BASE}/doc/{doc_id}/file/text"
    r = httpx.get(url, timeout=30)
    r.raise_for_status()
    return r.text


# @mcp.tool()
# def web_get_doc(doc_id: str) -> Dict[str, Any]:
#     """GET /doc/{doc_id} -> JSON doc (text + patches, etc.)"""
#     url = f"{BASE}/doc/{doc_id}"
#     r = httpx.get(url, timeout=20)
#     r.raise_for_status()
#     return r.json()


@mcp.tool()
def web_patch_doc(doc_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
    """POST /doc/{doc_id}/patch {data:{...}} -> JSON response"""
    url = f"{BASE}/doc/{doc_id}/patch"
    r = httpx.post(url, json={"data": data}, timeout=20)
    r.raise_for_status()
    return r.json()


@mcp.tool()
def web_patch_doc(doc_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
    """POST /doc/{doc_id}/patch {data:{...}} -> JSON response"""
    url = f"{BASE}/doc/{doc_id}/patch"
    r = httpx.post(url, json={"data": data}, timeout=20)
    r.raise_for_status()
    return r.json()


from mcp_henkel.server.mcp_server import mcp
from mcp_henkel.resources.resources import CSV_PATH
from typing import Any, Dict
import duckdb

OPEN_CUSTOMERS_CSV = CSV_PATH.glob("open_customer_data.csv")


@mcp.tool()
def execute_csv_sql(file: str, sql: str) -> List[Dict[str, Any]]:
    """
    Execute a SQL query (Read OR Write) on a CSV file using DuckDB.

    The CSV file is loaded into a mutable table named `t`.
    - SELECT: Returns the rows.
    - UPDATE/INSERT/DELETE: Modifies the data and OVERWRITES the original CSV file.

    WARNING: This is destructive. Write operations immediately overwrite the file.

    Args:
        file: CSV filename inside CSV_PATH.
        sql: SQL statement referencing `t`.

    Returns:
        Query result as a list of dictionaries. For write operations, returns an empty list
        or a confirmation message.
    """
    logger.info("execute_csv_sql: start file=%s", file)

    path = CSV_PATH / file
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file}")

    p = str(path).replace("'", "''")
    con = duckdb.connect(database=":memory:")

    #    We use read_csv_auto to detect types/headers.
    con.execute(f"CREATE TABLE t AS SELECT * FROM read_csv_auto('{p}')")

    #    We check for modification keywords to decide if we need to write back to disk.
    is_write_op = any(
        verb in sql.lower()
        for verb in ["insert", "update", "delete", "drop", "create", "alter"]
    )

    #    If it's a SELECT, this fetches data.
    #    If it's an UPDATE/DELETE, this modifies the in-memory table `t`.
    try:
        if is_write_op:
            con.execute(sql)

            #    Overwrite the original file with the current state of table `t`.
            #    We force HEADER and DELIMITER ',' to ensure standard CSV format.
            con.execute(f"COPY t TO '{p}' (HEADER, DELIMITER ',')")

            logger.info("execute_csv_sql: write-back completed for file=%s", file)
            return [{"status": "success", "file": file}]
        else:
            # Read-only path (no write-back needed)
            rows = con.execute(sql).fetchdf()
            logger.info("execute_csv_sql: read completed rows=%d", len(rows))
            return rows.to_dict(orient="records")

    except Exception as e:
        logger.error("execute_csv_sql: error=%s", str(e))
        raise e
    finally:
        con.close()


@mcp.tool()
def web_set_return(text: str) -> str:
    """POST /doc/return (text/plain) -> text/plain response"""
    url = f"{BASE}/doc/return"
    r = httpx.post(
        url,
        content=text.encode("utf-8"),
        headers={"Content-Type": "text/plain; charset=utf-8"},
        timeout=20,
    )
    r.raise_for_status()
    return r.text
