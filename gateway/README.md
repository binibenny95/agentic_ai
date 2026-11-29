# Mini Agent Execution Gateway

A small, runnable version of the gateway from [lego/12-tech-stack-and-implementation.md](../lego/12-tech-stack-and-implementation.md).
It runs the **same CI triage agent** as [triage/](../triage/), but the way the design describes:

- the team only writes a **definition file** ([agents/ci-triage-agent.yaml](agents/ci-triage-agent.yaml)) and a prompt
- the **gateway runs the loop** and makes every model and tool call
- every step is **saved in a database**, so a run can wait for approval and survive a restart
- a write needs **approval**, gets a **write key**, and is **never repeated**, even after a timeout
- every run has a **cost in €**, and the gateway **stops a run** before it spends more than the agent's
  `max_cost_per_run_eur` (prices come from [models.yaml](models.yaml); the demo prices are examples)

## Run it

```powershell
pip install -r requirements.txt          # adds fastapi, uvicorn, pyyaml

# 1. No API key, no GitHub: test the gateway logic with a fake model and fake GitHub
python -m gateway.selftest

# 2. The real thing. Terminal 1: the gateway
python -m gateway serve

# Terminal 2: "Anna's team app"
python -m gateway triage --repo owner/name            # most recent failed build
python -m gateway triage --repo owner/name --build 123
```

At the approval prompt you can answer **l** (later). The run then waits **in the database**.
You can even stop and restart the gateway. Then continue with:

```powershell
python -m gateway watch 881
python -m gateway show 881           # what the database holds: status, approvals, writes
python -m gateway usage              # my runs, tokens and cost this month, and my budget
```

Try the failure cases:

```powershell
python -m gateway triage --repo owner/name --as ben       # 403: ben may not use this agent
# lower anna's budget in gateway/budgets.yaml (no restart needed): warning at 80%, 429 at 100%
$env:GATEWAY_SIMULATE_TIMEOUT="after";  python -m gateway serve   # created, answer lost -> found by key
$env:GATEWAY_SIMULATE_TIMEOUT="before"; python -m gateway serve   # not created -> NEEDS_ATTENTION
```

The audit log is in `gateway/data/audit.jsonl`: metadata only (tools, tokens, timings, approvals, keys).

## The files, mapped to the design

| File | Design component | Was in triage/ |
| --- | --- | --- |
| [api.py](api.py) | **API**: login check, start run, approvals | `__main__.py` `ask_user()` |
| [worker.py](worker.py) | **Run engine**: the loop, memory from the store | `agent.py` `run_agent()` |
| [router.py](router.py) | **Model router**: approved models only | `config.py` |
| [tool_runner.py](tool_runner.py) | **Tool runner**: checks, approval, write key, timeout | `tools.py` `run_tool()` |
| [tools.py](tools.py) | Tool contract + GitHub tools (`find_by_key` for writes) | `tools.py` |
| [store.py](store.py) | **Run store**: runs, steps, approvals, writes | `messages` list |
| [registry.py](registry.py), [agents/](agents/), [models.yaml](models.yaml) | **Registry** + model registry | `TRIAGE_PROMPT`, `TRIAGE_TOOLS` |
| [audit.py](audit.py) | **Audit and cost log**, metadata only | `print(tokens)` |

## What is simplified (and what production would use)

| Here | Production |
| --- | --- |
| SQLite | PostgreSQL; workers claim runs with `FOR UPDATE SKIP LOCKED` |
| One worker thread inside the API process | Separate worker pods, many in parallel |
| Fake SSO: `token-anna`, `token-ben` | Company SSO; the API verifies the JWT |
| Every user uses your local `gh` login | Token broker: each employee's own GitHub token, from the secret store |
| Agents and models in YAML files | Registry tables, filled by each team's CI; the company's model registry |
| JSONL audit file | OpenTelemetry to the monitoring tool |
| No expiry job | A sweeper closes runs whose approval expired |
| Cost limit per run + monthly budget per user ([budgets.yaml](budgets.yaml)): warning at 80%, new runs refused (429) at 100% | A monthly budget per **team**, from the registry, with an alert to the team owner at 80% |
| Example prices in `models.yaml` | Prices from the company's model registry, kept up to date with the provider's price list |
