"""Mock the Anthropic Messages API and exercise the two-round flow."""
from __future__ import annotations

from unittest.mock import AsyncMock, patch


def _fake_response(content, stop_reason="end_turn"):
    """Build an httpx-style mock response object."""
    mock = AsyncMock()
    mock.status_code = 200
    mock.json = lambda: {"content": content, "stop_reason": stop_reason}
    return mock


def test_chat_simple_text(client):
    """Round 1 returns plain text → no tool call, no second round."""
    fake = _fake_response([{"type": "text", "text": "Hallo, Sven!"}])
    with patch("httpx.AsyncClient.post", new=AsyncMock(return_value=fake)):
        res = client.post("/api/chat", json={"message": "Hi", "history": []})
    assert res.status_code == 200
    body = res.json()
    assert body["reply"] == "Hallo, Sven!"
    assert body["tool_calls"] == []
    assert body["duration_ms"] >= 0


def test_chat_tool_use_two_rounds(client):
    """Round 1 → tool_use, Round 2 → final text. Verify tool was executed."""
    round1 = _fake_response(
        [
            {
                "type": "tool_use",
                "id": "toolu_1",
                "name": "list_clients",
                "input": {},
            }
        ],
        stop_reason="tool_use",
    )
    round2 = _fake_response([{"type": "text", "text": "Ich habe 5 Kunden gefunden."}])

    with patch("httpx.AsyncClient.post", new=AsyncMock(side_effect=[round1, round2])):
        res = client.post(
            "/api/chat",
            json={"message": "Liste Kunden", "history": []},
        )

    assert res.status_code == 200
    body = res.json()
    assert "5 Kunden" in body["reply"]
    assert len(body["tool_calls"]) == 1
    call = body["tool_calls"][0]
    assert call["tool"] == "list_clients"
    assert "clients" in call["result"]


def test_chat_history_passthrough(client):
    fake = _fake_response([{"type": "text", "text": "ok"}])
    with patch("httpx.AsyncClient.post", new=AsyncMock(return_value=fake)) as p:
        res = client.post(
            "/api/chat",
            json={
                "message": "weiter",
                "history": [
                    {"role": "user", "content": "hallo"},
                    {"role": "assistant", "content": "hi"},
                ],
            },
        )
    assert res.status_code == 200
    sent_payload = p.call_args.kwargs["json"]
    # 2 history entries + 1 new user message
    assert len(sent_payload["messages"]) == 3
    assert sent_payload["messages"][-1]["content"] == "weiter"
