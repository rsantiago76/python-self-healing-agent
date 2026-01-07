from __future__ import annotations

import subprocess
from typing import Optional

from agent.actions.base import Action
from agent.models import CheckResult, Status
from agent.config import AgentConfig


class CommandAction(Action):
    """Runs a whitelisted command as a remediation action.

    This is disabled unless `command_allowlist.enabled=true` and command is in allowlist.

    Config:
      check: check name to target
      when_status: "warn" or "fail" (default "fail")
      command: exact command string to run (must be allowlisted)
      timeout_seconds: default 10
    """

    def __init__(self, name: str, config: dict, agent_cfg: AgentConfig) -> None:
        super().__init__(name, config)
        self.agent_cfg = agent_cfg

    def applies_to(self, result: CheckResult) -> bool:
        target = str(self.config.get("check", ""))
        when = str(self.config.get("when_status", "fail")).lower()
        if result.name != target:
            return False
        if when == "warn":
            return result.status in (Status.WARN, Status.FAIL)
        return result.status == Status.FAIL

    def run(self, result: CheckResult) -> Optional[str]:
        if not self.agent_cfg.command_allowlist.enabled:
            return None

        cmd = str(self.config.get("command", "")).strip()
        if not cmd:
            return None
        if cmd not in set(self.agent_cfg.command_allowlist.allowed):
            return None

        timeout_s = float(self.config.get("timeout_seconds", 10.0))
        try:
            completed = subprocess.run(cmd.split(), capture_output=True, text=True, timeout=timeout_s)
            if completed.returncode == 0:
                return f"ran command: {cmd}"
            return f"command failed ({completed.returncode}): {cmd}"
        except Exception as exc:
            return f"command error: {exc}"
