"""list_clients tool – simulated MSP client inventory."""
from __future__ import annotations

import random
from typing import Any, Dict, List

_CLIENTS: List[Dict[str, Any]] = [
    {"id": "C-001", "name": "Müller AG", "tenant": "mueller.onmicrosoft.com", "endpoints": 42},
    {"id": "C-002", "name": "Schmidt GmbH", "tenant": "schmidt.onmicrosoft.com", "endpoints": 18},
    {"id": "C-003", "name": "Weber Logistik", "tenant": "weber.onmicrosoft.com", "endpoints": 76},
    {"id": "C-004", "name": "Becker Industries", "tenant": "becker.onmicrosoft.com", "endpoints": 134},
    {"id": "C-005", "name": "Hofmann Consulting", "tenant": "hofmann.onmicrosoft.com", "endpoints": 9},
]


def list_clients(filter: str | None = None) -> Dict[str, Any]:
    clients = _CLIENTS
    if filter:
        needle = filter.lower()
        clients = [c for c in clients if needle in c["name"].lower()]
    return {
        "count": len(clients),
        "clients": [
            {**c, "status": random.choice(["healthy", "healthy", "warning"])}
            for c in clients
        ],
    }
