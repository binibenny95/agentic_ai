"""The gateway's API: three calls for a team's app.

POST /runs                  start a run
GET  /runs/{id}             status, steps, and the approval card when waiting
POST /runs/{id}/approval    approve or reject
"""
import json
import threading
import time
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel

from . import audit, registry, store, worker

# Stand-in for company SSO: a token -> the employee it belongs to.
FAKE_SSO = {"token-anna": "anna", "token-ben": "ben"}


def current_user(authorization: str = Header(default="")) -> str:
    """Boundary 1: is this really the employee? (Real gateway: verify the SSO JWT.)"""
    user = FAKE_SSO.get(authorization.removeprefix("Bearer ").strip())
    if not user:
        raise HTTPException(401, "Not logged in")
    return user


@asynccontextmanager
async def lifespan(app: FastAPI):
    store.init()
    stop = threading.Event()
    t = threading.Thread(target=worker.work_forever, args=(stop,), daemon=True)
    t.start()           # demo: one worker in the same process. Production: separate worker pods.
    yield
    stop.set()


app = FastAPI(title="Agent Execution Gateway (demo)", lifespan=lifespan)


class StartRun(BaseModel):
    agent: str
    repo: str
    goal: str


class Decision(BaseModel):
    approve: bool
    fingerprint: str


@app.post("/runs")
def start_run(body: StartRun, user: str = Depends(current_user)):
    agent = registry.latest(body.agent)
    if not agent:
        raise HTTPException(404, f"No agent {body.agent!r}")
    if user not in agent.users:
        raise HTTPException(403, f"{user} may not use {agent.name}")

    # Monthly budget: checked only when a run starts. Runs already going may finish.
    budget, warn_at = registry.monthly_budget(user)
    spent = store.month_cost_eur(user)
    if budget is not None and spent >= budget:
        audit.event("run_refused", None, user=user, reason="monthly_budget",
                    spent_eur=round(spent, 6), budget_eur=budget)
        raise HTTPException(429, f"Monthly budget used up: {user} spent €{spent:.4f} of €{budget:.4f}. "
                                 "New runs are blocked until next month.")
    warning = None
    if budget is not None and spent >= warn_at * budget:
        warning = f"{user} has used {spent / budget:.0%} of the monthly budget (€{spent:.4f} of €{budget:.4f})."

    run_id = store.create_run(user, agent.name, agent.version, body.repo, body.goal)
    audit.event("run_started", run_id, user=user, agent=agent.name, agent_version=agent.version)
    if warning:
        audit.event("budget_warning", run_id, user=user, spent_eur=round(spent, 6), budget_eur=budget)
    return {"run_id": run_id, "status": "RUNNING", "warning": warning}


@app.get("/usage")
def usage(user: str = Depends(current_user)):
    """The logged-in employee's own usage this month, and their budget. Never someone else's."""
    u = store.month_usage(user)
    budget, warn_at = registry.monthly_budget(user)
    used = u["cost_eur"] / budget if budget else None
    return {"user": user, **u, "budget_eur": budget, "warn_at": warn_at, "used_fraction": used}


def _own_run(run_id: int, user: str) -> dict:
    run = store.get_run(run_id)
    if not run:
        raise HTTPException(404, "No such run")
    if run["user"] != user:
        raise HTTPException(403, "Only the employee who started the run can see or approve it")
    return run


@app.get("/runs/{run_id}")
def get_run(run_id: int, user: str = Depends(current_user)):
    run = _own_run(run_id, user)
    steps = []
    for s in store.load_steps(run_id):
        for b in s["content"]:
            if b.get("type") == "tool_use":
                steps.append({"step": s["n"], "tool_call": b["name"], "input": b["input"]})
            elif b.get("type") == "tool_result":
                steps.append({"step": s["n"], "result": str(b["content"])[:160], "error": b.get("is_error")})
    card = None
    a = store.pending_approval(run_id)
    if a and run["status"] == "WAITING_FOR_APPROVAL":
        card = {"tool": a["tool"], "input": json.loads(a["args"]), "fingerprint": a["fingerprint"],
                "expires_in_h": round((a["expires_at"] - time.time()) / 3600, 1)}
    return {**run, "steps": steps, "approval": card}


@app.post("/runs/{run_id}/approval")
def decide(run_id: int, body: Decision, user: str = Depends(current_user)):
    run = _own_run(run_id, user)                                   # only the employee who started it
    a = store.pending_approval(run_id)
    if not a or run["status"] != "WAITING_FOR_APPROVAL":
        raise HTTPException(409, "Nothing is waiting for approval (already decided?)")
    if time.time() > a["expires_at"]:
        raise HTTPException(409, "The approval has expired")
    if body.fingerprint != a["fingerprint"]:
        raise HTTPException(409, "The action changed. It needs a new approval.")

    store.decide_approval(a["key"], body.approve, user)
    store.update_run(run_id, status="RUNNING", message=None)       # a worker will pick it up again
    audit.event("approval_decided", run_id, key=a["key"], approved=body.approve, by=user)
    return {"run_id": run_id, "status": "RUNNING", "approved": body.approve}
