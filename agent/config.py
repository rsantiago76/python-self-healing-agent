from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

import yaml


@dataclass
class WebhookConfig:
    enabled: bool = False
    url: str = ""
    timeout_seconds: float = 3.0


@dataclass
class CommandAllowlist:
    enabled: bool = False
    allowed: List[str] = field(default_factory=list)


@dataclass
class AgentConfig:
    interval_seconds: float = 10.0
    webhook: WebhookConfig = field(default_factory=WebhookConfig)
    command_allowlist: CommandAllowlist = field(default_factory=CommandAllowlist)
    checks: List[Dict[str, Any]] = field(default_factory=list)
    actions: List[Dict[str, Any]] = field(default_factory=list)


def load_config(path: str) -> AgentConfig:
    with open(path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}

    webhook_raw = raw.get("webhook", {}) or {}
    allow_raw = raw.get("command_allowlist", {}) or {}

    cfg = AgentConfig(
        interval_seconds=float(raw.get("interval_seconds", 10.0)),
        webhook=WebhookConfig(
            enabled=bool(webhook_raw.get("enabled", False)),
            url=str(webhook_raw.get("url", "")),
            timeout_seconds=float(webhook_raw.get("timeout_seconds", 3.0)),
        ),
        command_allowlist=CommandAllowlist(
            enabled=bool(allow_raw.get("enabled", False)),
            allowed=list(allow_raw.get("allowed", []) or []),
        ),
        checks=list(raw.get("checks", []) or []),
        actions=list(raw.get("actions", []) or []),
    )
    return cfg
