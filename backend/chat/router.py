"""POST /api/chat – orchestrates Anthropic Claude API + MCP tool execution.

Two-phase pattern:
  Round 1: send conversation + tool defs → Claude may return tool_use blocks
  Round 2: execute tools, send tool_result blocks back → Claude produces the
           final natural-language reply.
"""
from __future__ import annotations

import logging
import time
from typing import Any, Dict, List

import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from config import get_settings
from tools.registry import execute_tool, get_anthropic_tools

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["chat"])

ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
ANTHROPIC_VERSION = "2023-06-01"

SYSTEM_PROMPT = (
    "Du bist der MSP Automation Copilot der UPGREAT AG. "
    "Du hilfst Managed-Service-Provider-Technikern dabei, Microsoft-365- und "
    "Windows-Server-Umgebungen ihrer Kunden zu überwachen, zu prüfen und "
    "Security-Baselines auszurollen. Du hast Zugriff auf MCP-Tools für Inventar, "
    "System-Health, Compliance-Checks, Baseline-Deployment und Disk-Alerts. "
    "Nutze Tools wenn die Antwort echte Daten benötigt. Antworte auf Deutsch, "
    "präzise und im Tonfall eines erfahrenen Senior-Engineers. Fasse Tool-Ergebnisse "
    "kurz zusammen statt sie roh auszugeben."
)


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    history: List[ChatMessage] = Field(default_factory=list)


class ToolCallRecord(BaseModel):
    tool: str
    input: Dict[str, Any]
    result: Dict[str, Any]


class ChatResponse(BaseModel):
    reply: str
    tool_calls: List[ToolCallRecord] = Field(default_factory=list)
    duration_ms: int


def _build_messages(history: List[ChatMessage], user_message: str) -> List[Dict[str, Any]]:
    msgs: List[Dict[str, Any]] = []
    for m in history:
        if m.role not in ("user", "assistant"):
            continue
        msgs.append({"role": m.role, "content": m.content})
    msgs.append({"role": "user", "content": user_message})
    return msgs


async def _call_anthropic(client: httpx.AsyncClient, payload: Dict[str, Any], api_key: str) -> Dict[str, Any]:
    headers = {
        "x-api-key": api_key,
        "anthropic-version": ANTHROPIC_VERSION,
        "content-type": "application/json",
    }
    resp = await client.post(ANTHROPIC_URL, json=payload, headers=headers, timeout=60.0)
    if resp.status_code >= 400:
        logger.error("Anthropic API error %s: %s", resp.status_code, resp.text)
        raise HTTPException(status_code=502, detail=f"Anthropic API error: {resp.status_code}")
    return resp.json()


def _extract_text(blocks: List[Dict[str, Any]]) -> str:
    return "\n".join(b.get("text", "") for b in blocks if b.get("type") == "text").strip()


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest) -> ChatResponse:
    settings = get_settings()
    started = time.perf_counter()

    if not settings.anthropic_api_key:
        raise HTTPException(status_code=503, detail="ANTHROPIC_API_KEY not configured")

    messages = _build_messages(req.history, req.message)
    tool_defs = get_anthropic_tools()
    tool_calls: List[ToolCallRecord] = []

    async with httpx.AsyncClient() as client:
        # ---------- Round 1 ----------
        round1_payload = {
            "model": settings.anthropic_model,
            "max_tokens": settings.anthropic_max_tokens,
            "system": SYSTEM_PROMPT,
            "tools": tool_defs,
            "messages": messages,
        }
        round1 = await _call_anthropic(client, round1_payload, settings.anthropic_api_key)
        content_blocks: List[Dict[str, Any]] = round1.get("content", [])
        stop_reason = round1.get("stop_reason")

        # ---------- Round 2 (only if Claude requested tools) ----------
        if stop_reason == "tool_use":
            tool_result_blocks: List[Dict[str, Any]] = []
            for block in content_blocks:
                if block.get("type") != "tool_use":
                    continue
                name = block["name"]
                tool_input = block.get("input") or {}
                try:
                    result = execute_tool(name, tool_input)
                    is_error = False
                except Exception as exc:
                    logger.exception("Tool %s failed", name)
                    result = {"error": str(exc)}
                    is_error = True
                tool_calls.append(ToolCallRecord(tool=name, input=tool_input, result=result))
                tool_result_blocks.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block["id"],
                        "content": [{"type": "text", "text": str(result)}],
                        "is_error": is_error,
                    }
                )

            round2_messages = messages + [
                {"role": "assistant", "content": content_blocks},
                {"role": "user", "content": tool_result_blocks},
            ]
            round2_payload = {
                "model": settings.anthropic_model,
                "max_tokens": settings.anthropic_max_tokens,
                "system": SYSTEM_PROMPT,
                "tools": tool_defs,
                "messages": round2_messages,
            }
            round2 = await _call_anthropic(client, round2_payload, settings.anthropic_api_key)
            content_blocks = round2.get("content", [])

    reply = _extract_text(content_blocks) or "(keine Antwort)"
    duration_ms = int((time.perf_counter() - started) * 1000)
    return ChatResponse(reply=reply, tool_calls=tool_calls, duration_ms=duration_ms)
