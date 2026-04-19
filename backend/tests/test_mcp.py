"""Cover the JSON-RPC MCP surface for all 5 tools."""
import pytest


def _rpc(client, method, params=None, req_id=1):
    payload = {"jsonrpc": "2.0", "id": req_id, "method": method}
    if params is not None:
        payload["params"] = params
    return client.post("/mcp", json=payload).json()


def test_mcp_get_info(client):
    res = client.get("/mcp")
    assert res.status_code == 200
    assert "protocolVersion" in res.json()


def test_mcp_initialize(client):
    body = _rpc(client, "initialize")
    assert body["result"]["serverInfo"]["name"] == "msp-automation-copilot"
    assert "capabilities" in body["result"]


def test_mcp_tools_list(client):
    body = _rpc(client, "tools/list")
    tools = body["result"]["tools"]
    names = {t["name"] for t in tools}
    assert names == {
        "list_clients",
        "get_system_health",
        "run_compliance_check",
        "deploy_security_baseline",
        "get_disk_alerts",
    }


@pytest.mark.parametrize(
    "name,args",
    [
        ("list_clients", {}),
        ("get_system_health", {"client_name": "Müller AG"}),
        ("run_compliance_check", {"client_name": "Schmidt GmbH"}),
        ("deploy_security_baseline", {"client_name": "Weber Logistik"}),
        ("get_disk_alerts", {"client_name": "Becker Industries"}),
    ],
)
def test_mcp_tools_call(client, name, args):
    body = _rpc(client, "tools/call", {"name": name, "arguments": args})
    assert "result" in body, body
    content = body["result"]["content"]
    assert content[0]["type"] == "text"
    assert body["result"]["isError"] is False


def test_mcp_unknown_method(client):
    body = _rpc(client, "does/not/exist")
    assert body["error"]["code"] == -32601


def test_mcp_unknown_tool(client):
    body = _rpc(client, "tools/call", {"name": "nope"})
    assert body["error"]["code"] == -32601
