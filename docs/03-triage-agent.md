# 03 — Our project: the CI triage agent

## What it does

Every hour it checks my repositories for failed builds.
For each failed build it finds the cause, creates a GitHub issue and tells me on Slack.
If I approve, it opens a pull request with a fix.

## The big picture (target design)

```
GitHub Actions — every hour
│
▼
Dispatcher (plain code, no AI)
│  - check every repo in my list for failed builds
│  - skip builds that already have an issue
│  - look for my approvals
│
▼
Agent (AI) — one failed build at a time
│  - read the logs and the code
│  - find the cause
│
▼
GitHub issue  +  Slack message
│
▼
I comment /approve-fix on the issue
│
▼
Next hour: agent opens a fix PR  →  I review and merge
```

## What works today (run by hand)

```
python -m triage run --repo X           python -m triage fix --repo X --issue N
        │                                         │
   TRIAGE MODE                               FIX MODE
   read runs, logs, code                     read the issue, read the code
        │                                         │
   "Create this issue? [y/N]"                edit files (kept in memory)
        │                                         │
   GitHub issue (label ci-triage)            shows diff: "Open this PR? [y/N]"
                                                  │
                                             branch ci-triage/issue-N → PR "Fixes #N"
                                                  │
                                             repo's own CI runs on the PR → I merge
```

Two modes, **one loop**. Each mode has its own instructions and its own tools.

## The five components (from doc 02)

| Component | In our agent |
|---|---|
| **Model** | Claude via the Anthropic API. `claude-haiku-5-5` while testing (cheapest), changeable with `--model` |
| **Instructions** | triage: "find why the build failed, then create an issue" · fix: "make the smallest change that fixes the issue, then open a PR" |
| **Tools** | see the table below |
| **Loop** | Python: ask Claude → run the tools it asks for → repeat until it answers (max 15 steps) |
| **Memory** | the list of messages in the current run (+ in fix mode: the staged edits) |

## Tools

| Tool | What it does | Type | Mode |
|---|---|---|---|
| `list_failed_runs` | lists recent failed builds | read | triage |
| `get_run_logs` | gets the error logs of a build | read | triage |
| `read_file` | reads a file or lists a folder | read | both |
| `find_files` | finds the full path of a file by name | read | both |
| `create_issue` | creates a GitHub issue with the findings | **write**, asks y/n | triage |
| `edit_file` | replaces a piece of text in a file, kept in memory | staged | fix |
| `open_pull_request` | creates branch, commits edits, opens PR | **write**, asks y/n | fix |

## Who does what

| | Dispatcher | Agent | Me |
|---|---|---|---|
| Find failed builds | ✅ | | |
| Find the cause | | ✅ | |
| Create issue + Slack message | | ✅ | |
| Approve a fix | | | ✅ |
| Open a fix PR | | ✅ (only after approval) | |
| Merge | | | ✅ |

## Safety rules

Already in the code:
- **Write tools ask first.** `create_issue` and `open_pull_request` only run after I answer `y`.
- **Each mode only gets its own tools.** Triage can't edit code; fix can't create issues.
- **One repo per run.** The repo is set by our code; Claude can't change it.
- **No duplicates.** Each issue has a hidden marker (`ci-triage: run 123`); one PR per issue.
- **Fix only works on open issues with the `ci-triage` label.** Our code checks this before Claude starts.
- **Edits are kept in memory** until I approve the diff; then they go to a new branch, never to `main`.
- **The agent never merges.**

Planned:
- Only **my** `/approve-fix` comment counts.

## Lessons from testing

- **Paths in build logs are often relative to a subfolder.** Claude wasted steps guessing until we added `find_files`.
- **GitHub code search was useless** for this (it returned nothing), so we replaced it with `find_files`.
- **Cost:** one triage run with Haiku ≈ 25–50k input tokens ≈ **less than 1 cent**.
- **Input tokens grow every step** because the full history (memory) is sent each time.
- **To improve:** the duplicate check happens *after* all the work and after my approval. Better: `list_failed_runs` should mark runs that already have an issue, so Claude skips them straight away.

## What it needs

Today (on my laptop):
- `gh` logged in, with write access to the repo (for issues, branches and PRs)
- `.env` with `ANTHROPIC_API_KEY`

Later (scheduled):
- `repos.txt`: the list of repos to watch
- a workflow file in `agentic_ai` that runs every hour (and can be started by hand)
- secrets: `GH_TOKEN` (GitHub), `ANTHROPIC_API_KEY` (Claude), `SLACK_WEBHOOK_URL` (Slack)

## Build plan

1. ✅ Triage one build, started by hand
2. ✅ Create the issue (asks y/n) · ⬜ Slack message
3. ⬜ Dispatcher checks all repos; runs hourly in GitHub Actions
4. ✅ Fix PR started by hand (`triage fix --issue N`) · ⬜ started by a `/approve-fix` comment

**Later:** an Approve button directly in Slack.
