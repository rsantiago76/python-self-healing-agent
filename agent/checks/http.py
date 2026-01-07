from __future__ import annotations

from typing import Any, Dict

import requests

from agent.models import CheckResult, Status
from agent.checks.base import Check


class HttpCheck(Check):
    """Checks an HTTP endpoint.

    Config:
      url: required
      timeout_seconds: default 2
      expect_status: default 200
    """

    def run(self) -> CheckResult:
        url = str(self.config.get("url", ""))
        if not url:
            return CheckResult(self.name, Status.FAIL, "missing url", None)

        timeout_s = float(self.config.get("timeout_seconds", 2.0))
        expect = int(self.config.get("expect_status", 200))

        try:
            r = requests.get(url, timeout=timeout_s)
            details = {"url": url, "status_code": r.status_code}
            if r.status_code != expect:
                return CheckResult(self.name, Status.FAIL, f"http unexpected status {r.status_code}", details)
            return CheckResult(self.name, Status.OK, "http ok", details)
        except Exception as exc:
            return CheckResult(
                self.name,
                Status.FAIL,
                f"http error: {exc}",
                {"url": url, "error": repr(exc)},
            )
