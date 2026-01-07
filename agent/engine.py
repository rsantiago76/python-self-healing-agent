from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from agent.config import AgentConfig
from agent.logging import get_logger, log_event
from agent.models import CheckResult, Incident, Status
from agent.reporter import Reporter
from agent.checks import DiskCheck, ProcessCheck, HttpCheck
from agent.actions import RestartProcessAction, CleanupTmpAction, CommandAction

logger = get_logger("agent")


def build_check(defn: Dict[str, Any]):
    kind = str(defn.get("type", "")).lower()
    name = str(defn.get("name", kind or "check"))
    cfg = dict(defn.get("config", {}) or {})

    if kind == "disk":
        return DiskCheck(name, cfg)
    if kind == "process":
        return ProcessCheck(name, cfg)
    if kind == "http":
        return HttpCheck(name, cfg)
    raise ValueError(f"Unknown check type: {kind}")


def build_actions(agent_cfg: AgentConfig) -> List:
    actions: List = []
    for defn in agent_cfg.actions:
        kind = str(defn.get("type", "")).lower()
        name = str(defn.get("name", kind or "action"))
        cfg = dict(defn.get("config", {}) or {})

        if kind == "restart_process":
            actions.append(RestartProcessAction(name, cfg))
        elif kind == "cleanup_tmp":
            actions.append(CleanupTmpAction(name, cfg))
        elif kind == "command":
            actions.append(CommandAction(name, cfg, agent_cfg))
        else:
            raise ValueError(f"Unknown action type: {kind}")
    return actions


class AgentEngine:
    def __init__(self, cfg: AgentConfig) -> None:
        self.cfg = cfg
        self.reporter = Reporter(cfg.webhook)
        self.checks = [build_check(c) for c in cfg.checks]
        self.actions = build_actions(cfg)

    def run_once(self) -> List[CheckResult]:
        results: List[CheckResult] = []
        for chk in self.checks:
            try:
                res = chk.run()
            except Exception as exc:
                res = CheckResult(chk.name, Status.FAIL, f"check error: {exc}", {"exception": repr(exc)})
            results.append(res)

            if res.status in (Status.WARN, Status.FAIL):
                action_taken = self._attempt_remediation(res)
                incident = Incident(
                    check=res.name,
                    status=res.status,
                    message=res.message,
                    details=res.details,
                    action_taken=action_taken,
                )
                self.reporter.report(incident)

        log_event(logger, logging.INFO, "run_complete", results=[r.__dict__ for r in results])
        return results

    def _attempt_remediation(self, result: CheckResult) -> Optional[str]:
        for action in self.actions:
            try:
                if action.applies_to(result):
                    taken = action.run(result)
                    if taken:
                        log_event(
                            logger,
                            logging.INFO,
                            "action_taken",
                            action=action.name,
                            check=result.name,
                            status=result.status.value,
                            detail=taken,
                        )
                        return f"{action.name}: {taken}"
            except Exception as exc:
                log_event(logger, logging.ERROR, "action_error", action=getattr(action, "name", "?"), error=str(exc))
        return None
