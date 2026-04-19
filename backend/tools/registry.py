"""Central MCP tool registry: schema definitions + dispatcher."""
from __future__ import annotations

from typing import Any, Callable, Dict, List

from .baseline import deploy_security_baseline
from .clients import list_clients
from .compliance import run_compliance_check
from .disk_alerts import get_disk_alerts
from .system_health import get_system_health

# JSON-Schema input definitions for each tool. These are advertised to MCP
# clients via tools/list and to the Anthropic API as `tools=[...]`.
TOOL_DEFINITIONS: List[Dict[str, Any]] = [
    {
        "name": "list_clients",
        "description": "Listet alle vom MSP verwalteten Kunden auf. Optional kann ein Namensfilter angegeben werden.",
        "input_schema": {
            "type": "object",
            "properties": {
                "filter": {
                    "type": "string",
                    "description": "Optionaler Substring-Filter auf den Kundennamen.",
                }
            },
        },
    },
    {
        "name": "get_system_health",
        "description": "Liefert aktuelle Telemetrie (CPU, RAM, Disk, Uptime) für die Endpoints eines Kunden.",
        "input_schema": {
            "type": "object",
            "properties": {
                "client_name": {"type": "string", "description": "Name des Kunden."}
            },
            "required": ["client_name"],
        },
    },
    {
        "name": "run_compliance_check",
        "description": "Führt eine Compliance-Prüfung (CIS / ISO 27001) gegen die Systeme eines Kunden aus.",
        "input_schema": {
            "type": "object",
            "properties": {
                "client_name": {"type": "string"},
                "framework": {
                    "type": "string",
                    "description": "Framework-ID, z.B. CIS-Level1 oder ISO27001.",
                },
            },
            "required": ["client_name"],
        },
    },
    {
        "name": "deploy_security_baseline",
        "description": "Rollt eine Microsoft Security Baseline (Intune/GPO) auf die Endpoints eines Kunden aus.",
        "input_schema": {
            "type": "object",
            "properties": {
                "client_name": {"type": "string"},
                "baseline": {"type": "string"},
            },
            "required": ["client_name"],
        },
    },
    {
        "name": "get_disk_alerts",
        "description": "Listet alle Hosts eines Kunden, deren Plattenbelegung über einem Schwellwert liegt.",
        "input_schema": {
            "type": "object",
            "properties": {
                "client_name": {"type": "string"},
                "threshold_percent": {"type": "integer", "minimum": 50, "maximum": 99},
            },
            "required": ["client_name"],
        },
    },
]

# Name → Callable dispatch table.
TOOL_DISPATCH: Dict[str, Callable[..., Dict[str, Any]]] = {
    "list_clients": list_clients,
    "get_system_health": get_system_health,
    "run_compliance_check": run_compliance_check,
    "deploy_security_baseline": deploy_security_baseline,
    "get_disk_alerts": get_disk_alerts,
}


def execute_tool(name: str, arguments: Dict[str, Any] | None) -> Dict[str, Any]:
    """Look up `name` in the dispatch table and call it with `arguments`."""
    if name not in TOOL_DISPATCH:
        raise KeyError(f"Unknown tool: {name}")
    return TOOL_DISPATCH[name](**(arguments or {}))


def get_anthropic_tools() -> List[Dict[str, Any]]:
    """Return tool definitions in the shape Anthropic's Messages API expects."""
    return [
        {
            "name": t["name"],
            "description": t["description"],
            "input_schema": t["input_schema"],
        }
        for t in TOOL_DEFINITIONS
    ]
