"""Command line.

  python -m gateway serve                                 # the gateway (API + one worker)
  python -m gateway triage --repo owner/name [--build N]  # "Anna's team app": start + watch
  python -m gateway watch 881                             # continue watching a run (e.g. after lunch)
  python -m gateway show 881                              # what the database holds for a run
  python -m gateway usage                                 # my runs, tokens and cost this month + budget

The app commands only talk HTTP to the gateway. They never call a model or a tool,
and they never hold a GitHub token. Use --as ben to try another employee.
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.request

URL = "http://127.0.0.1:8765"


def call(method: str, path: str, user: str, body: dict | None = None) -> dict:
    req = urllib.request.Request(
        URL + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer token-{user}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"Gateway said {e.code}: {json.loads(e.read()).get('detail')}")
    except urllib.error.URLError:
        sys.exit("Gateway not running. Start it with: python -m gateway serve")


def watch(run_id: int, user: str) -> None:
    seen = 0
    while True:
        run = call("GET", f"/runs/{run_id}", user)
        for s in run["steps"][seen:]:
            if "tool_call" in s:
                print(f"  [step {s['step']}] {s['tool_call']}({_short(s['input'])})")
            else:
                print(f"           -> {'ERROR ' if s['error'] else ''}{s['result'][:110]}")
        seen = len(run["steps"])
        status = run["status"]

        if status == "WAITING_FOR_APPROVAL" and run["approval"]:
            if not approve_card(run_id, user, run["approval"]):
                return
            continue
        if status in ("COMPLETED", "FAILED", "NEEDS_ATTENTION"):
            print(f"\n=== run {run_id}: {status} ===\n{run['message'] or ''}")
            print(f"\ntokens in={run['tokens_in']} out={run['tokens_out']}  cost=€{run['cost_eur']:.4f}")
            return
        time.sleep(1.5)


def approve_card(run_id: int, user: str, card: dict) -> bool:
    print("\n" + "=" * 64)
    print(f"  The agent wants to run: {card['tool']}   (expires in {card['expires_in_h']} h)")
    for k, v in card["input"].items():
        print(f"\n  --- {k} ---\n{v}")
    print("=" * 64)
    answer = input("Approve? [y]es / [n]o / [l]ater: ").strip().lower()
    if answer.startswith("l"):
        print(f"\nThe run waits in the gateway. Come back with: python -m gateway watch {run_id}")
        return False
    r = call("POST", f"/runs/{run_id}/approval", user,
             {"approve": answer.startswith("y"), "fingerprint": card["fingerprint"]})
    print(f"  -> {'approved' if r['approved'] else 'rejected'}, run resumes\n")
    return True


def show(run_id: int, user: str) -> None:
    from . import store  # reads the database directly, like an operator would
    run = call("GET", f"/runs/{run_id}", user)
    print(json.dumps({k: run[k] for k in ("id", "user", "agent", "agent_version", "model", "status",
                                          "tokens_in", "tokens_out", "cost_eur")}, indent=1))
    print("approvals + writes:", json.dumps(store.all_rows(run_id), indent=1))


def usage(user: str) -> None:
    u = call("GET", "/usage", user)
    print(f"Usage for {u['user']} in {u['month']}")
    print(f"  runs:        {u['runs']}")
    print(f"  tokens in:   {u['tokens_in']:,}")
    print(f"  tokens out:  {u['tokens_out']:,}")
    print(f"  cost:        €{u['cost_eur']:.4f}")
    if u["budget_eur"] is None:
        print("  budget:      none")
        return
    used = u["used_fraction"]
    state = ("BLOCKED: new runs are refused" if used >= 1
             else "WARNING: close to the limit" if used >= u["warn_at"] else "OK")
    bar = "#" * min(20, round(used * 20))
    print(f"  budget:      €{u['budget_eur']:.4f}  [{bar:<20}] {used:.0%}  {state}")
    print(f"  left:        €{max(0.0, u['budget_eur'] - u['cost_eur']):.4f}")


def _short(args: dict) -> str:
    return ", ".join(f"{k}={str(v)[:50]!r}" for k, v in args.items())


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(prog="gateway")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("serve")
    t = sub.add_parser("triage")
    t.add_argument("--repo", required=True)
    t.add_argument("--build", type=int, help="CI run id; default: most recent failure")
    for name in ("watch", "show"):
        sub.add_parser(name).add_argument("run_id", type=int)
    sub.add_parser("usage", help="your runs, tokens and cost this month, and your budget")
    for sp in sub.choices.values():
        sp.add_argument("--as", dest="user", default="anna")
    a = p.parse_args()

    if a.cmd == "serve":
        from dotenv import load_dotenv
        load_dotenv()
        import uvicorn
        uvicorn.run("gateway.api:app", host="127.0.0.1", port=8765, log_level="warning")
    elif a.cmd == "triage":
        goal = (f"Triage failed workflow run {a.build}." if a.build
                else "Triage the most recent failed workflow run.")
        r = call("POST", "/runs", a.user, {"agent": "ci-triage-agent", "repo": a.repo, "goal": goal})
        print(f"Started run {r['run_id']} for {a.user}")
        if r.get("warning"):
            print(f"  ⚠ Budget warning: {r['warning']}")
        print()
        watch(r["run_id"], a.user)
    elif a.cmd == "watch":
        watch(a.run_id, a.user)
    elif a.cmd == "show":
        show(a.run_id, a.user)
    elif a.cmd == "usage":
        usage(a.user)


if __name__ == "__main__":
    main()
