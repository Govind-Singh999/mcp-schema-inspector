"""Assemble ordered, captured MCP tools/list pages without network access.

The caller records the request cursor and corresponding response. Cursor
continuity proves only consistency of the supplied capture, not authenticity
or atomicity of a live server's tool inventory.
"""
from copy import deepcopy


def assemble_pages(pages, *, max_pages=100, max_tools=10000):
    """Return a flat tools manifest or raise ValueError for incomplete captures."""
    if type(max_pages) is not int or max_pages < 1:
        raise ValueError("max_pages must be a positive integer")
    if type(max_tools) is not int or max_tools < 1:
        raise ValueError("max_tools must be a positive integer")
    if not isinstance(pages, list) or not 1 <= len(pages) <= max_pages:
        raise ValueError("invalid page count")
    expected = None
    seen_cursors = set()
    seen_names = set()
    tools = []
    for index, page in enumerate(pages):
        if not isinstance(page, dict) or "requestCursor" not in page:
            raise ValueError("missing request cursor evidence")
        request = page["requestCursor"]
        if request is not None and not isinstance(request, str):
            raise ValueError("invalid request cursor")
        if request != expected:
            raise ValueError("request cursor does not match preceding page")
        response = page.get("response")
        if not isinstance(response, dict):
            raise ValueError("invalid response")
        if any(key in response for key in ("jsonrpc", "result", "error")):
            if (response.get("jsonrpc") != "2.0" or "error" in response
                    or type(response.get("id")) not in (str, int)
                    or "tools" in response or "nextCursor" in response):
                raise ValueError("expected successful JSON-RPC response")
            response = response.get("result")
        if not isinstance(response, dict) or not isinstance(response.get("tools"), list):
            raise ValueError("missing tools array")
        for tool in response["tools"]:
            if not isinstance(tool, dict):
                raise ValueError("invalid tool entry")
            name = tool.get("name")
            if not isinstance(name, str) or not name.strip() or name in seen_names:
                raise ValueError("invalid or duplicate tool name")
            if not isinstance(tool.get("inputSchema"), dict):
                raise ValueError("invalid input schema")
            if len(tools) >= max_tools:
                raise ValueError("tool count limit exceeded")
            seen_names.add(name)
            tools.append(deepcopy(tool))
        next_cursor = response.get("nextCursor")
        final = index == len(pages) - 1
        if next_cursor is None:
            if not final:
                raise ValueError("unexpected page after terminal response")
        else:
            if not isinstance(next_cursor, str):
                raise ValueError("invalid continuation cursor")
            if next_cursor in seen_cursors:
                raise ValueError("repeated continuation cursor")
            seen_cursors.add(next_cursor)
            if final:
                raise ValueError("incomplete capture")
        expected = next_cursor
    return {"tools": tools}
