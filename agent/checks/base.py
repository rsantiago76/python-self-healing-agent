from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict

from agent.models import CheckResult


class Check(ABC):
    def __init__(self, name: str, config: Dict[str, Any]) -> None:
        self.name = name
        self.config = config

    @abstractmethod
    def run(self) -> CheckResult:
        raise NotImplementedError
