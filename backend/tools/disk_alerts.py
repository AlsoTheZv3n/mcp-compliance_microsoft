"""get_disk_alerts tool – simulated low-disk-space alerts."""
from __future__ import annotations

import random
from datetime import datetime, timezone
from typing import Any, Dict, List

_HOSTS = ["DC01", "FS01", "SQL01", "EX01", "WEB01", "APP01", "BACKUP01"]


def get_disk_alerts(client_name: str, threshold_percent: int = 85) -> Dict[str, Any]:
    alerts: List[Dict[str, Any]] = []
    for host in random.sample(_HOSTS, k=random.randint(0, 4)):
        used = random.randint(threshold_percent, 99)
        alerts.append(
            {
                "host": f"{client_name.upper()[:3]}-{host}",
                "drive": random.choice(["C:", "D:", "E:"]),
                "used_percent": used,
                "free_gb": round(random.uniform(2, 40), 1),
                "severity": "critical" if used >= 95 else "warning",
            }
        )
    return {
        "client": client_name,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "threshold_percent": threshold_percent,
        "alert_count": len(alerts),
        "alerts": alerts,
    }
