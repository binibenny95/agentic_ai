"""Tool runner: the ONE place where a model's request becomes a real action.

Checks, in order:
  1. Is the tool in this agent's definition?          (model output is not trusted)
  2. Is the input in the right shape?
  3. Read  -> call it as the employee.
     Write -> approval first, then a write record, then the call with a key.
  4. Write times out -> UNKNOWN, look it up by key, never retry blindly.
"""
import hashlib
import json
import time
from dataclasses import dataclass

from . import audit, store
from .registry import Agent
from .tools import TOOLS, RunContext, ToolError, WriteTimeout

APPROVAL_TTL_S = 24 * 3600


@dataclass
class Outcome:
    text: str = ""
    is_error: bool = False
    paused: bool = False      # True: the run waits (approval or a person must check)


def fingerprint(tool: str, args: dict) -> str:
    return hashlib.sha256(f"{tool}:{json.dumps(args, sort_keys=True)}".encode()).hexdigest()[:16]


def github_token_for(user: str) -> None:
    """Token broker. Real gateway: swap the employee's login for THEIR GitHub token,
    kept in the secret store. Demo: every user maps to the local `gh` login."""
    return None


def run(run: dict, agent: Agent, step_n: int, name: str, args: dict) -> Outcome:
    # 1. Only tools from the agent's definition.
    if name not in agent.tools or name not in TOOLS:
        audit.event("tool_refused", run["id"], tool=name, reason="not in agent definition")
        return Outcome(f"Tool {name!r} is not allowed. Allowed: {', '.join(agent.tools)}", is_error=True)
    tool = TOOLS[name]

    # 2. Input shape.
    missing = [k for k in tool.schema["input_schema"].get("required", []) if k not in args]
    if missing:
        return Outcome(f"Missing arguments for {name}: {', '.join(missing)}", is_error=True)

    ctx = RunContext(repo=run["repo"], allowed_tools=list(agent.tools))  # repo is set by the gateway
    github_token_for(run["user"])

    if not tool.writes:
        return _read(run, tool, ctx, args)
    return _write(run, tool, ctx, step_n, args)


def _read(run, tool, ctx, args) -> Outcome:
    start = time.time()
    try:
        text = tool.func(ctx, **args)
        ok = True
    except (ToolError, TypeError) as e:
        text, ok = str(e), False
    audit.event("tool_call", run["id"], tool=tool.name, ok=ok, ms=int((time.time() - start) * 1000))
    return Outcome(text, is_error=not ok)


def _write(run, tool, ctx, step_n, args) -> Outcome:
    key = f"run-{run['id']}-step-{step_n}"
    fp = fingerprint(tool.name, args)

    # Already done? Never twice.
    w = store.get_write(key)
    if w and w["status"] == "DONE":
        return Outcome(f"Already done: {w['result']}")
    if w and w["status"] in ("PENDING", "UNKNOWN"):
        # A crash or timeout left it unclear. Look it up; don't call again.
        return _check_unknown(run, tool, ctx, key)

    # Approval.
    a = store.get_approval(key)
    if a is None:
        store.create_approval(key, run["id"], tool.name, args, fp, APPROVAL_TTL_S)
        store.update_run(run["id"], status="WAITING_FOR_APPROVAL",
                         message=f"Waiting for approval: {tool.name}")
        audit.event("approval_requested", run["id"], tool=tool.name, key=key, fingerprint=fp)
        return Outcome(paused=True)
    if a["status"] == "PENDING":
        store.update_run(run["id"], status="WAITING_FOR_APPROVAL")
        return Outcome(paused=True)
    if a["status"] == "REJECTED":
        return Outcome("The user did NOT approve this action. Do not retry it; give your final answer.")
    if a["fingerprint"] != fp:
        return Outcome("This action differs from what was approved. Not run.", is_error=True)

    # Approved: save the write record BEFORE calling.
    store.save_write(key, run["id"], "PENDING")
    store.mark_approval_used(key)
    try:
        url = tool.func(ctx, **args, key=key)
    except WriteTimeout as e:
        audit.event("write_timeout", run["id"], tool=tool.name, key=key)
        return _check_unknown(run, tool, ctx, key, reason=str(e))
    except (ToolError, TypeError) as e:
        store.save_write(key, run["id"], "FAILED", str(e))
        audit.event("write", run["id"], tool=tool.name, key=key, status="FAILED")
        return Outcome(str(e), is_error=True)

    store.save_write(key, run["id"], "DONE", url)
    audit.event("write", run["id"], tool=tool.name, key=key, status="DONE")
    return Outcome(f"Issue created: {url}")


def _check_unknown(run, tool, ctx, key, reason="") -> Outcome:
    """Unknown, not failed. Look for the key; if we can't be sure, ask a person."""
    store.save_write(key, run["id"], "UNKNOWN")
    try:
        found = tool.find_by_key(ctx, key)
    except ToolError:
        found = None
    if found:
        store.save_write(key, run["id"], "DONE", found)
        audit.event("write", run["id"], tool=tool.name, key=key, status="DONE", recovered=True)
        return Outcome(f"Issue created: {found}")

    store.update_run(run["id"], status="NEEDS_ATTENTION",
                     message=f"{tool.name} timed out ({reason or 'unknown'}). The issue may or may not "
                             f"exist. Please check GitHub for key {key}. No automatic retry.")
    audit.event("needs_attention", run["id"], tool=tool.name, key=key)
    return Outcome(paused=True)
