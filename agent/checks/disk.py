from __future__ import annotations

import shutil
from typing import Any, Dict

from agent.models import CheckResult, Status
from agent.checks.base import Check


class DiskCheck(Check):
    """Checks disk usage for a path.

    Config:
      path: filesystem path (default "/")
      warn_percent: e.g. 80
      fail_percent: e.g. 90
    """

    def run(self) -> CheckResult:
        path = str(self.config.get("path", "/"))
        warn = float(self.config.get("warn_percent", 80))
        fail = float(self.config.get("fail_percent", 90))

        usage = shutil.disk_usage(path)
        used_percent = (usage.used / usage.total) * 100.0

        details = {"path": path, "used_percent": round(used_percent, 2)}
        if used_percent >= fail:
            return CheckResult(self.name, Status.FAIL, f"disk usage high ({used_percent:.1f}%)", details)
        if used_percent >= warn:
            return CheckResult(self.name, Status.WARN, f"disk usage elevated ({used_percent:.1f}%)", details)
        return CheckResult(self.name, Status.OK, "disk ok", details)
