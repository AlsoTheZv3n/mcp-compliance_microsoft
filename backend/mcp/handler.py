"""MCP JSON-RPC 2.0 handler.

Implements the three core methods clients use:
- initialize         → server capability handshake
- tools/list         → advertise available tools
- tools/call         → invoke a tool and return its content
"""
from __future__ import annotations

import json
import logging
from typing import Any, Dict

from tools.registry import TOOL_DEFINITIONS, execute_tool

logger = logging.getLogger(__name__)

MCP_PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "msp-automation-copilot", "version": "0.1.0"}

# Standard JSON-RPC error codes
PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602
INTERNAL_ERROR = -32603


def _ok(req_id: Any, result: Dict[str, Any]) -> Dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _err(req_id: Any, code: int, message: str) -> Dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def handle_request(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Dispatch a single JSON-RPC request to the right method handler."""
    req_id = payload.get("id")
    method = payload.get("method")
    params = payload.get("params") or {}

    if payload.get("jsonrpc") != "2.0" or not method:
        return _err(req_id, INVALID_REQUEST, "Invalid JSON-RPC 2.0 request")

    logger.info("MCP method=%s id=%s", method, req_id)

    try:
        if method == "initialize":
            return _ok(
                req_id,
                {
                    "protocolVersion": MCP_PROTOCOL_VERSION,
                    "capabilities": {"tools": {"listChanged": False}},
                    "serverInfo": SERVER_INFO,
                },
            )

        if method == "tools/list":
            return _ok(req_id, {"tools": TOOL_DEFINITIONS})

        if method == "tools/call":
            name = params.get("name")
            arguments = params.get("arguments") or {}
            if not name:
                return _err(req_id, INVALID_PARAMS, "Missing 'name' in tools/call params")
            try:
                result = execute_tool(name, arguments)
            except KeyError as exc:
                return _err(req_id, METHOD_NOT_FOUND, str(exc))
            except TypeError as exc:
                return _err(req_id, INVALID_PARAMS, f"Invalid arguments: {exc}")
            return _ok(
                req_id,
                {
                    "content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}],
                    "isError": False,
                },
            )

        return _err(req_id, METHOD_NOT_FOUND, f"Unknown method: {method}")

    except Exception as exc:  # pragma: no cover - safety net
        logger.exception("MCP handler error")
        return _err(req_id, INTERNAL_ERROR, str(exc))
