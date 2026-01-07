from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from agent.models import CheckResult


class Action(ABC):
    def __init__(self, name: str, config: Dict[str, Any]) -> None:
        self.name = name
        self.config = config

    @abstractmethod
    def applies_to(self, result: CheckResult) -> bool:
        raise NotImplementedError

    @abstractmethod
    def run(self, result: CheckResult) -> Optional[str]:
        """Return a human-readable action string if taken."""
        raise NotImplementedError
