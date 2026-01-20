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
        key=lambda d: _parse_created_at(
            d.get("created_at", "1970-01-01T00:00:00Z")),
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
