"""The tool contract, and the tools the gateway offers.

Read tools are reused from triage/tools.py. The write tool (create_issue) is the
gateway's own version: it hides the WRITE KEY in the issue, and it has a
`find_by_key` so a timeout can be checked safely.
"""
import json
import os
from dataclasses import dataclass
from typing import Callable

from triage import tools as triage_tools
from triage.tools import ISSUE_LABEL, RunContext, ToolError


class WriteTimeout(Exception):
    """The write call timed out: it may or may not have happened."""


@dataclass(frozen=True)
class GatewayTool:
    name: str
    func: Callable[..., str]
    schema: dict                     # Anthropic tool format
    writes: bool = False             # writes always need approval
    find_by_key: Callable[[RunContext, str], str | None] | None = None  # required for writes


# --- the write tool --------------------------------------------------------

def _marker(key: str) -> str:
    return f"<!-- gateway-write-key: {key} -->"


def create_issue(ctx: RunContext, run_id: int, title: str, body: str, key: str) -> str:
    # Demo switch: GATEWAY_SIMULATE_TIMEOUT=before|after
    #   before -> the call "times out" before GitHub got it (nothing created)
    #   after  -> GitHub created the issue, but the answer was lost
    simulate = os.getenv("GATEWAY_SIMULATE_TIMEOUT", "").lower()
    if simulate == "before":
        raise WriteTimeout("simulated timeout before the issue was created")

    triage_tools._gh("label", "create", ISSUE_LABEL, "-R", ctx.repo, "--force",
                     "--color", "D93F0B", "--description", "Created by the CI triage agent")
    full_body = f"{body}\n\n---\n_Created by ci-triage-agent via the gateway._\n{_marker(key)}"
    url = triage_tools._gh("issue", "create", "-R", ctx.repo, "--title", title,
                           "--body", full_body, "--label", ISSUE_LABEL).strip()
    if simulate == "after":
        raise WriteTimeout("simulated timeout after the issue was created")
    return url


def find_issue_by_key(ctx: RunContext, key: str) -> str | None:
    out = triage_tools._gh("issue", "list", "-R", ctx.repo, "--label", ISSUE_LABEL, "--state", "all",
                           "--limit", "100", "--json", "url,body")
    for issue in json.loads(out):
        if _marker(key) in (issue.get("body") or ""):
            return issue["url"]
    return None


# --- the catalogue ------------------------------------------------------------

def _read(name: str) -> GatewayTool:
    t = triage_tools.TOOLS[name]
    return GatewayTool(name, t.func, t.schema())


TOOLS: dict[str, GatewayTool] = {
    **{n: _read(n) for n in ["list_failed_runs", "get_run_logs", "read_file", "find_files"]},
    "create_issue": GatewayTool(
        "create_issue", create_issue, triage_tools.TOOLS["create_issue"].schema(),
        writes=True, find_by_key=find_issue_by_key,
    ),
}

__all__ = ["TOOLS", "GatewayTool", "RunContext", "ToolError", "WriteTimeout"]
