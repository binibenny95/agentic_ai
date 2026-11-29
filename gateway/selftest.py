"""Offline self-test: fake model + fake GitHub, REAL store, worker, tool runner and API code.

  python -m gateway.selftest

Proves, with no API key and no GitHub writes:
  A  pause for approval, only Anna can approve, double-click refused, resume without re-asking the model
  B  write times out AFTER GitHub created it -> found by key, no duplicate
  C  write times out BEFORE -> NEEDS_ATTENTION, no blind retry
  D  rejected -> nothing written
  E  worker crashed mid-write -> resume looks up the key instead of writing again
  F  cost limit reached -> run stops before the next model call
  G  monthly budget per user: warning at 80%, new runs refused (429) at 100%
  +  the audit log holds no content
"""
import dataclasses
import sys
from pathlib import Path
from types import SimpleNamespace

sys.stdout.reconfigure(encoding="utf-8")
TMP = Path(__file__).parent / "data" / "selftest"
TMP.mkdir(parents=True, exist_ok=True)

from gateway import api, audit, registry, router, store, tools, worker  # noqa: E402
from fastapi import HTTPException  # noqa: E402

store.DB_PATH = TMP / "test.db"
audit.AUDIT_PATH = TMP / "audit.jsonl"
for p in (store.DB_PATH, audit.AUDIT_PATH):
    p.unlink(missing_ok=True)
store.init()


class Block(SimpleNamespace):
    def model_dump(self, **_):
        return {k: v for k, v in vars(self).items()}


SCRIPT = [
    ("tool_use", [Block(type="text", text="Reading logs"),
                  Block(type="tool_use", id="t1", name="get_run_logs", input={"run_id": 123})]),
    ("tool_use", [Block(type="tool_use", id="t2", name="create_issue",
                        input={"run_id": 123, "title": "CI failure", "body": "Root cause..."})]),
    ("end_turn", [Block(type="text", text="Done. Issue: see above")]),
]
model_calls = []


def fake_call(model, system, messages, tools_):
    # assert the conversation is rebuilt correctly from the store
    i = sum(1 for m in messages if m["role"] == "assistant")
    model_calls.append(i)
    stop, content = SCRIPT[i]
    return SimpleNamespace(content=content, stop_reason=stop, usage=SimpleNamespace(input_tokens=100, output_tokens=10))


router.call = fake_call

created = []      # fake GitHub issues: (key, url)
mode = {"timeout": ""}


def fake_logs(ctx, run_id):
    return "error: The getter 'baseUrl' isn't defined"


def fake_create(ctx, run_id, title, body, key):
    if mode["timeout"] == "before":
        raise tools.WriteTimeout("before")
    url = f"https://github.com/x/y/issues/{40 + len(created)}"
    created.append((key, url))
    if mode["timeout"] == "after":
        raise tools.WriteTimeout("after")
    return url


def fake_find(ctx, key):
    return next((u for k, u in created if k == key), None)


tools.TOOLS["get_run_logs"] = dataclasses.replace(tools.TOOLS["get_run_logs"], func=fake_logs)
tools.TOOLS["create_issue"] = dataclasses.replace(tools.TOOLS["create_issue"], func=fake_create, find_by_key=fake_find)


def start(user="anna"):
    return api.start_run(api.StartRun(agent="ci-triage-agent", repo="x/y", goal="Triage 123"), user=user)["run_id"]


def approve(run_id, yes=True, user="anna", fp=None):
    card = api.get_run(run_id, user="anna")["approval"]
    return api.decide(run_id, api.Decision(approve=yes, fingerprint=fp or card["fingerprint"]), user=user)


def expect_http(code, fn):
    try:
        fn()
    except HTTPException as e:
        assert e.status_code == code, (e.status_code, e.detail)
        return e.detail
    raise AssertionError(f"expected HTTP {code}")


# ---- A: happy path ----
print("A happy path")
expect_http(403, lambda: start("ben"))
r = start()
assert r == 881, r
worker.run_loop(r)
run = api.get_run(r, user="anna")
assert run["status"] == "WAITING_FOR_APPROVAL" and run["approval"]["tool"] == "create_issue", run["status"]
assert not created
print("  paused, card:", run["approval"]["input"]["title"], "fp", run["approval"]["fingerprint"])
expect_http(403, lambda: approve(r, user="ben"))
fp_saved = run["approval"]["fingerprint"]
expect_http(409, lambda: approve(r, fp="wrong"))
approve(r)
expect_http(409, lambda: approve(r, fp=fp_saved))     # double click
calls_before = len(model_calls)
worker.run_loop(r)                                   # resume: must NOT call model for the pending tool call
run = api.get_run(r, user="anna")
assert run["status"] == "COMPLETED", run
assert len(created) == 1 and created[0][0] == f"run-{r}-step-3", created
assert len(model_calls) == calls_before + 1, model_calls  # only the final turn
print("  completed, key", created[0][0], "| rows:", store.all_rows(r)["writes"][0]["status"])

# ---- B: timeout AFTER GitHub created it -> found by key, no duplicate ----
print("B timeout after create")
model_calls.clear(); created.clear(); mode["timeout"] = "after"
r = start(); worker.run_loop(r); approve(r); worker.run_loop(r)
run = store.get_run(r)
assert run["status"] == "COMPLETED", run
assert len(created) == 1 and store.get_write(created[0][0])["status"] == "DONE"
print("  recovered via key, issues created:", len(created))

# ---- C: timeout BEFORE -> not found -> NEEDS_ATTENTION, no retry ----
print("C timeout before create")
created.clear(); mode["timeout"] = "before"
r = start(); worker.run_loop(r); approve(r); worker.run_loop(r)
run = store.get_run(r)
assert run["status"] == "NEEDS_ATTENTION" and not created, run
print("  ", run["status"], "|", run["message"][:80])

# ---- D: reject -> nothing written ----
print("D reject")
mode["timeout"] = ""
r = start(); worker.run_loop(r); approve(r, yes=False); worker.run_loop(r)
assert store.get_run(r)["status"] == "COMPLETED" and not created and not store.all_rows(r)["writes"]
print("   completed, no write")

# ---- E: crash after write record PENDING -> resume checks by key, does not call create again ----
print("E crash mid-write")
r = start(); worker.run_loop(r); approve(r)
key = f"run-{r}-step-3"
store.save_write(key, r, "PENDING")                  # the worker died right after saving PENDING
created.append((key, "https://github.com/x/y/issues/99"))   # ...but GitHub had created it
worker.run_loop(r)
assert store.get_run(r)["status"] == "COMPLETED" and len(created) == 1, created
print("   completed, create called 0 extra times")

# ---- F: cost limit -> stopped BEFORE the next model call, nothing written ----
print("F cost limit")
first = store.get_run(881)
assert first["cost_eur"] > 0, first          # every run now has a cost in EUR
print(f"   run 881 cost: €{first['cost_eur']:.6f} for {first['tokens_in']}+{first['tokens_out']} tokens")
key_v3 = ("ci-triage-agent", 3)
normal = registry.AGENTS[key_v3]
one_call = registry.cost_eur(registry.approved_models(("tool_use",))[0], 100, 10)
registry.AGENTS[key_v3] = dataclasses.replace(normal, max_cost_eur=one_call * 0.5)   # less than one call
model_calls.clear(); created.clear()
r = start(); worker.run_loop(r)
run = store.get_run(r)
assert run["status"] == "FAILED" and "Cost limit" in run["message"], run
assert len(model_calls) == 1 and not store.all_rows(r)["approvals"], (model_calls, store.all_rows(r))
registry.AGENTS[key_v3] = normal
print("  ", run["message"])

# ---- G: monthly budget per user, checked when a run starts ----
print("G monthly budget")
spent = store.month_cost_eur("anna")
assert spent > 0, spent
real_budget = registry.monthly_budget
registry.monthly_budget = lambda user: (spent / 0.9, 0.8)          # 90% used -> starts, with a warning
res = api.start_run(api.StartRun(agent="ci-triage-agent", repo="x/y", goal="Triage 123"), user="anna")
assert res["warning"] and "90%" in res["warning"], res
print("   90% used: started, warning:", res["warning"])
store.update_run(res["run_id"], status="COMPLETED")                # leave the queue empty
registry.monthly_budget = lambda user: (spent, 0.8)                # 100% used -> refused
detail = expect_http(429, start)
assert store.get_run(res["run_id"] + 1) is None                    # no run was created
registry.monthly_budget = real_budget
print("   100% used: 429,", detail)

# ---- audit: metadata only ----
text = audit.AUDIT_PATH.read_text()
assert "baseUrl" not in text and "Root cause" not in text
print("audit lines:", len(text.splitlines()), "- no content leaked")
print("ALL OK")
