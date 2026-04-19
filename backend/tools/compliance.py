"""run_compliance_check tool – simulated CIS / ISO 27001 audit."""
from __future__ import annotations

import random
from datetime import datetime, timezone
from typing import Any, Dict

_CHECKS = [
    "BitLocker enabled on system drive",
    "Windows Defender real-time protection",
    "Automatic Windows Updates configured",
    "SMBv1 disabled",
    "Guest account disabled",
    "Password policy: min length 14",
    "Account lockout threshold ≤ 5",
    "Audit logon events enabled",
    "Firewall enabled on all profiles",
    "RDP NLA required",
]


def run_compliance_check(client_name: str, framework: str = "CIS-Level1") -> Dict[str, Any]:
    results = []
    passed = 0
    for check in _CHECKS:
        ok = random.random() > 0.2
        if ok:
            passed += 1
        results.append({"control": check, "status": "PASS" if ok else "FAIL"})
    return {
        "client": client_name,
        "framework": framework,
        "executed_at": datetime.now(timezone.utc).isoformat(),
        "score_percent": round(passed / len(_CHECKS) * 100, 1),
        "passed": passed,
        "failed": len(_CHECKS) - passed,
        "results": results,
    }
