from mcp_henkel.server.mcp_server import mcp
from mcp_henkel.resources.resources import CSV_PATH
import csv
from typing import Any, Dict, List
import duckdb
import logging

logger = logging.getLogger(__name__)


@mcp.tool()
def get_files_list() -> List[str]:
    """
    List all CSV files available in the database.

    Returns:
        Sorted list of filenames (including .csv extension).
    """
    files = sorted(p.name for p in CSV_PATH.glob("*.csv"))
    for f in files:
        logger.info("get_files_list: found file=%s", f)
    return files


@mcp.tool()
def get_schema(file: str) -> List[str]:
    """
    Return the column names (header) of a CSV file.

    Args:
        file: CSV filename inside CSV_PATH (including .csv).

    Returns:
        List of column names in the order they appear in the CSV header.
    """
    path = CSV_PATH / file
    if not path.exists():
        logger.warning("get_schema: file not found file=%s path=%s", file, path)
        raise FileNotFoundError(f"File not found: {file}")

    with path.open("r", encoding="utf-8", newline="") as f:
        fieldnames = csv.DictReader(f).fieldnames or []
        logger.info("get_schema: file=%s columns=%d", file, len(fieldnames))
        logger.debug("get_schema: file=%s fieldnames=%r", file, fieldnames)
        return fieldnames


#
#
# # TODO du hast die Resource ignoriert
# @mcp.tool()
# def execute_csv_sql(file: str, sql: str) -> List[Dict[str, Any]]:
#     """
#     Execute a read-only SQL SELECT query on a CSV file using DuckDB.
#
#     The CSV file is exposed to DuckDB as a VIEW named `t`. Your SQL must query
#     from `t`, e.g. `SELECT * FROM t LIMIT 10`.
#
#     Safety:
#         - Only SELECT queries are allowed.
#         - Write operations (INSERT/UPDATE/DELETE/DROP/CREATE/ALTER) are rejected.
#
#     Args:
#         file: CSV filename inside CSV_PATH (including .csv).
#         sql: SQL SELECT statement referencing `t`.
#
#     Returns:
#         Query result as a list of dictionaries (one dict per row).
#     """
#     logger.info("execute_csv_sql: start file=%s", file)
#     logger.debug("execute_csv_sql: sql=%r", sql)
#
#     if not sql or "select" not in sql.lower():
#         logger.warning("execute_csv_sql: rejected non-select sql=%r", sql)
#         raise ValueError("Only SELECT queries are allowed.")
#     if any(
#         x in sql.lower()
#         for x in ["insert", "update", "delete", "drop", "create", "alter"]
#     ):
#         logger.warning("execute_csv_sql: rejected write-operation sql=%r", sql)
#         raise ValueError("Write operations are not allowed.")
#
#     path = CSV_PATH / file
#     if not path.exists():
#         logger.warning("execute_csv_sql: file not found file=%s path=%s", file, path)
#         raise FileNotFoundError(f"File not found: {file}")
#
#     p = str(path).replace("'", "''")
#     logger.debug("execute_csv_sql: csv_path=%r", str(path))
#
#     con = duckdb.connect(database=":memory:")
#
#     con.execute(f"CREATE VIEW t AS SELECT * FROM read_csv_auto('{p}')")
#
#     rows = con.execute(sql).fetchdf()
#     logger.info(
#         "execute_csv_sql: done file=%s rows=%d cols=%d",
#         file,
#         int(rows.shape[0]),
#         int(rows.shape[1]),
#     )
#
#     return rows.to_dict(orient="records")
