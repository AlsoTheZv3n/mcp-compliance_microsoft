"""FastAPI entry point for the MSP Automation Copilot backend."""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any, Dict

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from chat.router import router as chat_router
from config import get_settings
from mcp.handler import MCP_PROTOCOL_VERSION, SERVER_INFO, handle_request

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("msp-copilot")

settings = get_settings()

app = FastAPI(
    title="MSP Automation Copilot",
    version="0.1.0",
    description="FastAPI backend exposing MCP tools + Claude chat orchestration.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)


@app.get("/health")
async def health() -> Dict[str, Any]:
    return {
        "status": "ok",
        "env": settings.environment,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/mcp")
async def mcp_info() -> Dict[str, Any]:
    return {
        "protocolVersion": MCP_PROTOCOL_VERSION,
        "serverInfo": SERVER_INFO,
        "transport": "http",
        "endpoint": "/mcp",
    }


@app.post("/mcp")
async def mcp_rpc(request: Request) -> Dict[str, Any]:
    payload = await request.json()
    return handle_request(payload)


@app.on_event("startup")
async def _startup() -> None:
    logger.info("MSP Copilot starting (env=%s)", settings.environment)
