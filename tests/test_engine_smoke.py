from agent.config import AgentConfig
from agent.engine import AgentEngine

def test_engine_constructs_and_runs_once():
    cfg = AgentConfig(
        interval_seconds=1,
        checks=[
            {"type": "disk", "name": "disk", "config": {"path": "/", "warn_percent": 0, "fail_percent": 101}},
        ],
        actions=[],
    )
    eng = AgentEngine(cfg)
    results = eng.run_once()
    assert len(results) == 1
