# agentic_ai

A CI-failure triage agent, built step by step to learn how agents work.

- **Triage:** finds why a GitHub Actions build failed and creates a GitHub issue.
- **Fix:** reads that issue, edits the code and opens a pull request.

Both ask for approval (y/n) before writing anything to GitHub.
See [docs/](docs/) for the design and the current status ([docs/03](docs/03-triage-agent.md)).

## Repo structure

```
agentic_ai/
├── docs/                         design notes, read in order
│   ├── 01-why-custom-agents.md     why build our own agents
│   ├── 02-components-of-an-agent.md  model, instructions, tools, loop, memory
│   └── 03-triage-agent.md          design, status and lessons of this project
│
├── triage/                       the agent's code
│   ├── __main__.py                 command line: `run`, `fix`, `tool` + the y/n approval prompt
│   ├── agent.py                    the loop + instructions for triage and fix mode
│   ├── tools.py                    the tools, RunContext and run_tool()
│   └── config.py                   which Claude model to use
│
├── .env.example                  template for your .env (API key)
├── requirements.txt              Python packages
└── README.md
```

How the code maps to the five components (see [docs/02](docs/02-components-of-an-agent.md)):

| Component | Where |
|---|---|
| Model | `config.py` |
| Instructions | `agent.py`: `TRIAGE_PROMPT`, `FIX_PROMPT` |
| Tools | `tools.py`: `TOOLS`, `TRIAGE_TOOLS`, `FIX_TOOLS` |
| Loop | `agent.py`: `run_agent()` |
| Memory | `agent.py`: the `messages` list · `tools.py`: `RunContext.staged` (edits in fix mode) |

`run_tool()` in `tools.py` is the one place where Claude's requests become real actions.
It checks that the tool is allowed in this mode and asks for approval before write tools.

## Setup

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
gh auth status                        # the tools use your GitHub login (needs write access for issues/PRs)
copy .env.example .env                # then put your Claude API key in .env
```

Model: `claude-haiku-5-5` by default (cheapest, for testing).
Change it with `--model claude-sonnet-5-5` or the `CLAUDE_MODEL` environment variable.

## Usage

```powershell
# 1. triage: find why a build failed, create an issue (asks y/n first)
.venv\Scripts\python -m triage run --repo owner/name
.venv\Scripts\python -m triage run --repo owner/name --run-id 123456

# 2. fix: read a ci-triage issue, edit the code, open a pull request (shows the diff, asks y/n)
.venv\Scripts\python -m triage fix --repo owner/name --issue 12

# debug: call one tool directly, without Claude (no API key needed)
.venv\Scripts\python -m triage tool --repo owner/name find_files '{"name": "app.py"}'
```

Notes:
- Triage won't create a second issue for the same build (it also checks **closed** issues).
- Fix only works on **open** issues with the `ci-triage` label, and opens one PR per issue
  on branch `ci-triage/issue-<N>`.
