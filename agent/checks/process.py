from __future__ import annotations

from typing import Any, Dict, Optional

import psutil

from agent.models import CheckResult, Status
from agent.checks.base import Check


class ProcessCheck(Check):
    """Checks whether a process is running.

    Config:
      name: process name substring (preferred)
      pid: specific pid (optional)
      min_count: minimum matching processes (default 1)
    """

    def run(self) -> CheckResult:
        name = self.config.get("name")
        pid = self.config.get("pid")
        min_count = int(self.config.get("min_count", 1))

        count = 0
        matched = []

        for p in psutil.process_iter(attrs=["pid", "name", "cmdline"]):
            try:
                if pid is not None and int(pid) == p.info["pid"]:
                    count += 1
                    matched.append({"pid": p.info["pid"], "name": p.info.get("name")})
                elif name:
                    pn = (p.info.get("name") or "").lower()
                    cmd = " ".join(p.info.get("cmdline") or []).lower()
                    if str(name).lower() in pn or str(name).lower() in cmd:
                        count += 1
                        matched.append({"pid": p.info["pid"], "name": p.info.get("name")})
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        details = {"min_count": min_count, "found": count, "matched": matched[:5]}
        if count < min_count:
            return CheckResult(self.name, Status.FAIL, "process not running", details)
        return CheckResult(self.name, Status.OK, "process running", details)
