"""Tools for the CI triage agent, backed by the `gh` CLI.

The model never calls these directly. It returns a tool-call *request*;
`run_tool` is the single place where requests become real actions. That is
where we check which tools are allowed and ask for approval for write tools.
"""
import base64
import difflib
import json
import subprocess
from dataclasses import dataclass, field
from typing import Callable

MAX_OUTPUT_CHARS = 12_000  # keep tool results small
ISSUE_LABEL = "ci-triage"


class ToolError(Exception):
    """A tool failure the model should see and can react to."""


@dataclass
class RunContext:
    """Everything our code knows about the current run. The model can't change it."""
    repo: str
    allowed_tools: list[str]
    issue_number: int | None = None
    # Fix mode: edits are held here until the PR is approved. path -> (original, updated)
    staged: dict[str, tuple[str, str]] = field(default_factory=dict)


def _gh(*args: str, stdin: str | None = None) -> str:
    try:
        proc = subprocess.run(
            ["gh", *args], input=stdin, capture_output=True, text=True,
            encoding="utf-8", timeout=60,
        )
    except subprocess.TimeoutExpired as e:
        raise ToolError(f"gh timed out: {' '.join(args[:3])}") from e
    if proc.returncode != 0:
        raise ToolError(proc.stderr.strip() or f"gh exited with {proc.returncode}")
    return proc.stdout


def _truncate(text: str, keep: str = "tail") -> str:
    if len(text) <= MAX_OUTPUT_CHARS:
        return text
    note = f"\n...[truncated {len(text) - MAX_OUTPUT_CHARS} chars]...\n"
    # For logs the error is usually at the end, so keep the tail.
    return note + text[-MAX_OUTPUT_CHARS:] if keep == "tail" else text[:MAX_OUTPUT_CHARS] + note


def _get_contents(repo: str, path: str, ref: str | None = None):
    """Raw GitHub contents API response for a file or folder."""
    endpoint = f"repos/{repo}/contents/{path.strip('/')}"
    if ref:
        endpoint += f"?ref={ref}"
    try:
        return json.loads(_gh("api", endpoint))
    except ToolError as e:
        if "404" in str(e):
            # Tell the model how to recover instead of just "not found".
            raise ToolError(
                f"Path not found: '{path}'. Paths in build logs are often relative to a "
                "subfolder. Use find_files to locate the file by name."
            ) from e
        raise


def _decode(data: dict) -> str:
    return base64.b64decode(data.get("content", "")).decode("utf-8")


# --- read tools -----------------------------------------------------------

def list_failed_runs(ctx: RunContext, limit: int = 5) -> str:
    out = _gh(
        "run", "list", "-R", ctx.repo, "--status", "failure", "--limit", str(min(limit, 20)),
        "--json", "databaseId,workflowName,displayTitle,headBranch,headSha,event,createdAt,url",
    )
    runs = json.loads(out)
    return json.dumps(runs, indent=1) if runs else "No failed runs found."


def get_run_logs(ctx: RunContext, run_id: int) -> str:
    return _truncate(_gh("run", "view", str(run_id), "-R", ctx.repo, "--log-failed"), keep="tail")


def read_file(ctx: RunContext, path: str, ref: str | None = None) -> str:
    # In fix mode, show the staged (edited) version so the model sees its own changes.
    if not ref and path.strip("/") in ctx.staged:
        return ctx.staged[path.strip("/")][1]
    data = _get_contents(ctx.repo, path, ref)
    if isinstance(data, list):  # a folder
        return "Directory listing:\n" + "\n".join(f"{i['type']}: {i['path']}" for i in data)
    return _truncate(_decode(data), keep="head")


def find_files(ctx: RunContext, name: str, ref: str | None = None) -> str:
    """Find files whose path contains `name`, at any commit."""
    tree = json.loads(_gh("api", f"repos/{ctx.repo}/git/trees/{ref or 'HEAD'}?recursive=1"))
    matches = [
        i["path"] for i in tree.get("tree", [])
        if i["type"] == "blob" and name.lower() in i["path"].lower()
    ]
    if not matches:
        return f"No files with '{name}' in their path."
    shown = matches[:50]
    more = f"\n...and {len(matches) - 50} more" if len(matches) > 50 else ""
    return "\n".join(shown) + more


# --- triage: create issue -------------------------------------------------

def _marker(run_id: int) -> str:
    # Hidden in the issue body. Lets us detect that this run was already triaged.
    return f"<!-- ci-triage: run {run_id} -->"


def find_existing_issue(repo: str, run_id: int) -> str | None:
    """Return the URL of an issue already created for this run, if any."""
    out = _gh(
        "issue", "list", "-R", repo, "--label", ISSUE_LABEL, "--state", "all",
        "--limit", "100", "--json", "url,body",
    )
    for issue in json.loads(out):
        if _marker(run_id) in (issue.get("body") or ""):
            return issue["url"]
    return None


def create_issue(ctx: RunContext, run_id: int, title: str, body: str) -> str:
    existing = find_existing_issue(ctx.repo, run_id)
    if existing:
        return f"An issue for run {run_id} already exists: {existing}. Not creating another."

    # Make sure the label exists (--force: no error if it already does).
    _gh("label", "create", ISSUE_LABEL, "-R", ctx.repo, "--force",
        "--color", "D93F0B", "--description", "Created by the CI triage agent")

    full_body = f"{body}\n\n---\n_Created by the CI triage agent._\n{_marker(run_id)}"
    url = _gh("issue", "create", "-R", ctx.repo, "--title", title, "--body", full_body,
              "--label", ISSUE_LABEL).strip()
    return f"Issue created: {url}"


# --- fix mode: edit files, open PR ----------------------------------------

def get_issue(repo: str, number: int) -> dict:
    """Used by our code (not a tool) to load the issue the fix is for."""
    return json.loads(_gh("issue", "view", str(number), "-R", repo,
                          "--json", "number,title,body,state,url,labels"))


def edit_file(ctx: RunContext, path: str, old_text: str, new_text: str) -> str:
    """Replace one exact piece of text in a file. Held in memory until the PR is approved."""
    path = path.strip("/")
    if path in ctx.staged:
        original, current = ctx.staged[path]
    else:
        data = _get_contents(ctx.repo, path)  # latest version on the default branch
        if isinstance(data, list):
            raise ToolError(f"'{path}' is a folder, not a file.")
        original = current = _decode(data)

    count = current.count(old_text)
    if count == 0:
        raise ToolError("old_text was not found in the file. Read the file again and copy the text exactly.")
    if count > 1:
        raise ToolError(f"old_text appears {count} times. Include more surrounding lines so it is unique.")

    ctx.staged[path] = (original, current.replace(old_text, new_text, 1))
    return f"Edit staged for {path}. Files changed so far: {', '.join(ctx.staged)}"


def staged_diff(ctx: RunContext) -> str:
    parts = []
    for path, (original, updated) in ctx.staged.items():
        parts.extend(difflib.unified_diff(
            original.splitlines(keepends=True), updated.splitlines(keepends=True),
            fromfile=f"a/{path}", tofile=f"b/{path}",
        ))
    return "".join(parts) or "(no changes)"


def _fix_branch(ctx: RunContext) -> str:
    return f"ci-triage/issue-{ctx.issue_number}"


def open_pull_request(ctx: RunContext, title: str, body: str) -> str:
    if not ctx.staged:
        raise ToolError("No edits staged. Use edit_file first.")
    repo, branch = ctx.repo, _fix_branch(ctx)

    # One PR per issue: if the branch already exists, don't make another.
    existing = json.loads(_gh("pr", "list", "-R", repo, "--head", branch, "--state", "all",
                              "--json", "url"))
    if existing:
        return f"A PR for issue #{ctx.issue_number} already exists: {existing[0]['url']}"

    # 1. New branch from the latest commit on the default branch.
    default = json.loads(_gh("api", f"repos/{repo}"))["default_branch"]
    base_sha = json.loads(_gh("api", f"repos/{repo}/git/ref/heads/{default}"))["object"]["sha"]
    try:
        _gh("api", "-X", "POST", f"repos/{repo}/git/refs",
            "-f", f"ref=refs/heads/{branch}", "-f", f"sha={base_sha}")
    except ToolError as e:
        raise ToolError(f"Could not create branch '{branch}' (does it already exist?): {e}") from e

    # 2. One commit per changed file.
    for path, (_, updated) in ctx.staged.items():
        file_sha = _get_contents(repo, path, branch)["sha"]
        payload = {
            "message": f"Fix CI failure (#{ctx.issue_number}): update {path}",
            "content": base64.b64encode(updated.encode("utf-8")).decode("ascii"),
            "branch": branch,
            "sha": file_sha,
        }
        _gh("api", "-X", "PUT", f"repos/{repo}/contents/{path}", "--input", "-",
            stdin=json.dumps(payload))

    # 3. Open the PR. "Fixes #N" closes the issue automatically when the PR is merged.
    url = _gh("pr", "create", "-R", repo, "--head", branch, "--base", default,
              "--title", title,
              "--body", f"{body}\n\nFixes #{ctx.issue_number}\n\n---\n_Opened by the CI triage agent._",
              ).strip()
    return f"Pull request opened: {url}"


# --- registry -------------------------------------------------------------

@dataclass(frozen=True)
class Tool:
    name: str
    func: Callable[..., str]
    description: str
    parameters: dict
    writes: bool = False  # write tools need approval before they run
    # Extra info shown to the human at approval time (e.g. the diff).
    preview: Callable[[RunContext], dict] | None = None

    def schema(self) -> dict:
        # Anthropic tool format: name, description, input_schema
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.parameters,
        }


TOOLS: dict[str, Tool] = {
    t.name: t
    for t in [
        Tool(
            "list_failed_runs", list_failed_runs,
            "List the most recent failed GitHub Actions workflow runs for the repository.",
            {"type": "object", "properties": {
                "limit": {"type": "integer", "description": "Max runs to return (1-20).", "default": 5},
            }},
        ),
        Tool(
            "get_run_logs", get_run_logs,
            "Get the logs of the failed steps of a workflow run. Output is the tail of the log.",
            {"type": "object", "properties": {
                "run_id": {"type": "integer", "description": "The run's databaseId."},
            }, "required": ["run_id"]},
        ),
        Tool(
            "read_file", read_file,
            "Read a file (or list a directory) from the repository at an optional git ref.",
            {"type": "object", "properties": {
                "path": {"type": "string", "description": "Full repo-relative path, e.g. 'src/app.py'."},
                "ref": {"type": "string", "description": "Branch, tag or commit SHA. Defaults to the default branch."},
            }, "required": ["path"]},
        ),
        Tool(
            "find_files", find_files,
            "Find files in the repository whose path contains the given text, e.g. 'api_service.dart'. "
            "Use this to get the full path before read_file.",
            {"type": "object", "properties": {
                "name": {"type": "string", "description": "File name or part of a path."},
                "ref": {"type": "string", "description": "Branch, tag or commit SHA. Defaults to the default branch."},
            }, "required": ["name"]},
        ),
        Tool(
            "create_issue", create_issue,
            "Create a GitHub issue describing the build failure. Call this once, after you have "
            "found the root cause. Needs human approval.",
            {"type": "object", "properties": {
                "run_id": {"type": "integer", "description": "The failed run's databaseId."},
                "title": {"type": "string", "description": "CI failure: <workflow> on <branch> — <short cause>"},
                "body": {"type": "string", "description": "Markdown with sections: Run, Failure, Root cause, Suggested fix."},
            }, "required": ["run_id", "title", "body"]},
            writes=True,
        ),
        Tool(
            "edit_file", edit_file,
            "Replace one exact piece of text in a file (latest version on the default branch). "
            "old_text must match exactly once; include a few surrounding lines to make it unique. "
            "Edits are only staged; nothing is written until open_pull_request is approved.",
            {"type": "object", "properties": {
                "path": {"type": "string", "description": "Full repo-relative path."},
                "old_text": {"type": "string", "description": "Exact text to replace, copied from read_file."},
                "new_text": {"type": "string", "description": "Replacement text."},
            }, "required": ["path", "old_text", "new_text"]},
        ),
        Tool(
            "open_pull_request", open_pull_request,
            "Open a pull request with all staged edits, on a new branch. Call once, after all edits "
            "are staged. Needs human approval.",
            {"type": "object", "properties": {
                "title": {"type": "string", "description": "Fix: <short description>"},
                "body": {"type": "string", "description": "Markdown: what was wrong and what this PR changes."},
            }, "required": ["title", "body"]},
            writes=True,
            preview=lambda ctx: {"branch": _fix_branch(ctx), "changes": staged_diff(ctx)},
        ),
    ]
}

TRIAGE_TOOLS = ["list_failed_runs", "get_run_logs", "read_file", "find_files", "create_issue"]
FIX_TOOLS = ["read_file", "find_files", "edit_file", "open_pull_request"]


def tool_schemas(names: list[str]) -> list[dict]:
    return [TOOLS[n].schema() for n in names]


# An approval function gets the tool name and what to show, and returns True/False.
Approver = Callable[[str, dict], bool]


def run_tool(ctx: RunContext, name: str, args: dict, approve: Approver) -> tuple[str, bool]:
    """Execute one model-requested tool call.

    Returns (result_text, is_error). Never raises: errors go back to the
    model so it can try something else.

    - Only tools allowed for this run (ctx.allowed_tools) can run.
    - `ctx.repo` is set by our code, so the agent can't touch other repositories.
    - Write tools only run if `approve(...)` returns True.
    """
    if name not in ctx.allowed_tools or name not in TOOLS:
        return f"Tool {name!r} is not available. Available: {', '.join(ctx.allowed_tools)}", True
    tool = TOOLS[name]
    args = dict(args or {})

    if tool.writes:
        shown = {**args, **(tool.preview(ctx) if tool.preview else {})}
        if not approve(name, shown):
            return "The user did NOT approve this action. Do not retry it; give your final answer.", False

    try:
        return tool.func(ctx, **args), False
    except TypeError as e:  # wrong/missing argument names from the model
        return f"Bad arguments for {name}: {e}", True
    except ToolError as e:
        return str(e), True
