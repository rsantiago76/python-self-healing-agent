from __future__ import annotations

import psutil
from typing import Any, Dict, Optional

from agent.actions.base import Action
from agent.models import CheckResult, Status


class RestartProcessAction(Action):
    """Attempts to restart a process by killing matching processes.

    NOTE: This is a demo-safe action. In real life you'd likely restart a service manager
    (systemd, supervisor, kubernetes, etc.) rather than killing arbitrary processes.

    Config:
      check: check name to target
      process_name: substring to match
      max_kill: max processes to kill per run (default 3)
    """

    def applies_to(self, result: CheckResult) -> bool:
        return result.status == Status.FAIL and result.name == str(self.config.get("check", ""))

    def run(self, result: CheckResult) -> Optional[str]:
        proc_name = str(self.config.get("process_name", ""))
        if not proc_name:
            return None

        max_kill = int(self.config.get("max_kill", 3))
        killed = 0

        for p in psutil.process_iter(attrs=["pid", "name", "cmdline"]):
            try:
                pn = (p.info.get("name") or "").lower()
                cmd = " ".join(p.info.get("cmdline") or []).lower()
                if proc_name.lower() in pn or proc_name.lower() in cmd:
                    p.terminate()
                    killed += 1
                    if killed >= max_kill:
                        break
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        if killed:
            return f"terminated {killed} processes matching '{proc_name}'"
        return None
