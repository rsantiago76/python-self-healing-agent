from __future__ import annotations

import logging
from typing import Optional

import requests

from agent.config import WebhookConfig
from agent.logging import get_logger, log_event
from agent.models import Incident

logger = get_logger("agent")


class Reporter:
    def __init__(self, webhook: WebhookConfig) -> None:
        self.webhook = webhook

    def report(self, incident: Incident) -> None:
        # Always log locally
        log_event(
            logger,
            logging.WARNING,
            "incident",
            check=incident.check,
            status=incident.status.value,
            message=incident.message,
            details=incident.details,
            action_taken=incident.action_taken,
        )

        if not self.webhook.enabled or not self.webhook.url:
            return

        try:
            requests.post(
                self.webhook.url,
                json={
                    "check": incident.check,
                    "status": incident.status.value,
                    "message": incident.message,
                    "details": incident.details,
                    "action_taken": incident.action_taken,
                },
                timeout=self.webhook.timeout_seconds,
            )
        except Exception as exc:
            log_event(logger, logging.ERROR, "webhook_error", error=str(exc))
