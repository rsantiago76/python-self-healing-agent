from __future__ import annotations

import argparse
import logging
import signal
import time

from agent.config import load_config
from agent.engine import AgentEngine
from agent.logging import get_logger, log_event, bind, clear

logger = get_logger("agent")

_stop = False


def _handle_sigterm(signum, frame) -> None:  # noqa: ANN001
    global _stop
    _stop = True


def main() -> int:
    parser = argparse.ArgumentParser(description="Python monitoring & self-healing agent")
    parser.add_argument("--config", required=True, help="Path to YAML config")
    args = parser.parse_args()

    cfg = load_config(args.config)
    engine = AgentEngine(cfg)

    signal.signal(signal.SIGINT, _handle_sigterm)
    signal.signal(signal.SIGTERM, _handle_sigterm)

    log_event(logger, logging.INFO, "agent_start", interval_seconds=cfg.interval_seconds)

    while not _stop:
        clear()
        bind(ts=int(time.time()))
        engine.run_once()
        time.sleep(cfg.interval_seconds)

    log_event(logger, logging.INFO, "agent_stop")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
