from __future__ import annotations

import json
import logging
import sys
from contextvars import ContextVar
from typing import Any, Dict

_ctx: ContextVar[Dict[str, Any]] = ContextVar("agent_log_ctx", default={})


def bind(**fields: Any) -> None:
    cur = dict(_ctx.get())
    cur.update(fields)
    _ctx.set(cur)


def clear() -> None:
    _ctx.set({})


def get_logger(name: str = "agent") -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        h = logging.StreamHandler(sys.stdout)
        h.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(h)
        logger.propagate = False
        logger.setLevel(logging.INFO)
    return logger


def log_event(logger: logging.Logger, level: int, event: str, **fields: Any) -> None:
    payload: Dict[str, Any] = {"event": event}
    payload.update(_ctx.get())
    payload.update(fields)

    def _default(o: Any) -> str:
        return repr(o)

    logger.log(level, json.dumps(payload, default=_default, separators=(",", ":")))
