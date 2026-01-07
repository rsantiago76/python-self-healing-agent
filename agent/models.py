from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, Optional


class Status(str, Enum):
    OK = "ok"
    WARN = "warn"
    FAIL = "fail"


@dataclass(frozen=True)
class CheckResult:
    name: str
    status: Status
    message: str
    details: Optional[Dict[str, Any]] = None


@dataclass(frozen=True)
class Incident:
    check: str
    status: Status
    message: str
    details: Optional[Dict[str, Any]]
    action_taken: Optional[str]
