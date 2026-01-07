# python-self-healing-agent

A **Python monitoring + self-healing agent** that demonstrates platform reliability skills:
- Pluggable checks (disk, process, HTTP endpoint)
- Automated recovery actions (restart process, cleanup temp files, restart service hook)
- Incident reporting (structured logs + optional webhook)
- YAML configuration
- Runs as a long-lived service (includes systemd unit)
- Testable design with unit tests

> Portfolio goal: show you can build operational software that detects issues and remediates safely.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

pip install -U pip
pip install -r requirements.txt

python -m agent.run --config config/agent.yaml
```

## Configuration

Edit `config/agent.yaml`:
- checks (disk, process, http)
- thresholds
- remediation actions
- run interval
- optional webhook for alerting

## systemd (Linux)

Copy:
- `systemd/agent.service` -> `/etc/systemd/system/python-self-healing-agent.service`
- update paths and user
Then:
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now python-self-healing-agent
sudo systemctl status python-self-healing-agent
```

## Safety notes

- Recovery actions are **explicit** and **whitelisted** from config.
- The agent will not run arbitrary shell unless you enable the `command` action and provide a fixed allowlist.
- Always test in non-prod first.

## License
MIT
