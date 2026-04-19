"""get_system_health tool – simulated endpoint telemetry."""
from __future__ import annotations

import random
from datetime import datetime, timezone
from typing import Any, Dict


def get_system_health(client_name: str) -> Dict[str, Any]:
    cpu = round(random.uniform(5, 85), 1)
    memory = round(random.uniform(30, 90), 1)
    disk = round(random.uniform(20, 95), 1)
    status = "healthy" if cpu < 75 and memory < 85 and disk < 90 else "warning"
    return {
        "client": client_name,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "status": status,
        "metrics": {
            "cpu_percent": cpu,
            "memory_percent": memory,
            "disk_percent": disk,
            "uptime_hours": random.randint(1, 720),
        },
        "active_alerts": random.randint(0, 3),
    }
