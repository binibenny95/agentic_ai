"""CLI entry point.

  python -m triage run  --repo owner/name [--run-id 123]   # triage a failed build -> issue
  python -m triage fix  --repo owner/name --issue 12       # fix an issue -> pull request
  python -m triage tool --repo owner/name find_files '{"name": "app.py"}'   # one tool, no model
"""
import argparse
import json
import sys

from .tools import TOOLS, RunContext, run_tool


def ask_user(tool_name: str, shown: dict) -> bool:
    """Approval in the terminal: show what the agent wants to do, ask y/n."""
    print("\n" + "=" * 60)
    print(f"The agent wants to run: {tool_name}")
    for key, value in shown.items():
        print(f"\n--- {key} ---\n{value}")
    print("=" * 60)
    answer = input("Approve? [y/N] ").strip().lower()
    return answer in ("y", "yes")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(prog="triage", description="CI failure triage agent")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="triage a failed build and create an issue")
    r.add_argument("--repo", required=True, help="owner/name")
    r.add_argument("--run-id", type=int, help="specific workflow run to triage")

    f = sub.add_parser("fix", help="fix a triage issue and open a pull request")
    f.add_argument("--repo", required=True, help="owner/name")
    f.add_argument("--issue", type=int, required=True, help="issue number")

    for s in (r, f):
        s.add_argument("--model", help="Claude model id (default: claude-haiku-5-5)")
        s.add_argument("--max-steps", type=int, default=15)
        s.add_argument("-q", "--quiet", action="store_true")

    t = sub.add_parser("tool", help="call a single tool without the model (debugging)")
    t.add_argument("--repo", required=True)
    t.add_argument("name", choices=sorted(TOOLS))
    t.add_argument("args", nargs="?", default="{}", help="JSON arguments")

    a = p.parse_args()
    if a.cmd == "tool":
        ctx = RunContext(repo=a.repo, allowed_tools=list(TOOLS))
        result, is_error = run_tool(ctx, a.name, json.loads(a.args), approve=ask_user)
        print(("ERROR: " if is_error else "") + result)
        return

    import os
    from dotenv import load_dotenv
    load_dotenv()  # reads ANTHROPIC_API_KEY (and CLAUDE_MODEL) from a .env file, if present
    if not os.getenv("ANTHROPIC_API_KEY"):
        sys.exit("Set ANTHROPIC_API_KEY first (your Claude API key).")

    from . import agent  # imported here so `tool` works without an API key
    from .config import get_model

    model = get_model(a.model)
    print(f"model={model} repo={a.repo}\n")
    kw = dict(max_steps=a.max_steps, verbose=not a.quiet)
    if a.cmd == "run":
        print(agent.triage(model, a.repo, a.run_id, ask_user, **kw))
    else:
        print(agent.fix(model, a.repo, a.issue, ask_user, **kw))


if __name__ == "__main__":
    main()
