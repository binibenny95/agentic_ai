"""Run engine: the same loop as triage/agent.py, with two differences:

1. Memory is rebuilt from the run store, not kept in a Python list.
2. Every step is saved before the next one, and the worker simply returns
   when the run must wait. Any worker can continue the run later.
"""
import threading
import time
import traceback

from . import audit, registry, router, store, tool_runner
from .tools import TOOLS


def load_messages(run: dict) -> list:
    messages = [{"role": "user", "content": run["goal"]}]
    for s in store.load_steps(run["id"]):
        role = "assistant" if s["kind"] == "model_reply" else "user"
        messages.append({"role": role, "content": s["content"]})
    return messages


def run_loop(run_id: int) -> None:
    run = store.get_run(run_id)
    agent = registry.get(run["agent"], run["agent_version"])       # pinned version
    system = agent.prompt.format(repo=run["repo"])
    tools = [TOOLS[n].schema for n in agent.tools]

    if not run["model"]:
        model = router.pick_model(agent)
        store.update_run(run_id, model=model["id"])
        run["model"] = model["id"]
    model = next(m for m in registry.approved_models(agent.needs) if m["id"] == run["model"])

    while True:
        messages = load_messages(run)
        model_turns = sum(1 for m in messages if m["role"] == "assistant")

        last = messages[-1]
        if last["role"] == "assistant":
            # Resuming: the last model reply has tool calls without results yet.
            # Don't ask the model again; finish those calls.
            step_n = len(messages) - 1
            blocks = last["content"]
        else:
            if model_turns >= agent.max_steps:
                store.update_run(run_id, status="FAILED", message=f"Stopped after {agent.max_steps} steps")
                audit.event("run_finished", run_id, status="FAILED", reason="max_steps")
                return
            # Cost limit: checked BEFORE each model call, because money spent can't be taken back.
            spent = store.get_run(run_id)["cost_eur"]
            if spent >= agent.max_cost_eur:
                store.update_run(run_id, status="FAILED",
                                 message=f"Cost limit reached: spent €{spent:.4f} of €{agent.max_cost_eur:.4f}. "
                                         "The saved steps are kept.")
                audit.event("run_finished", run_id, status="FAILED", reason="cost_limit",
                            cost_eur=round(spent, 6), limit_eur=agent.max_cost_eur)
                return
            response = router.call(model, system, messages, tools)
            u = response.usage
            cost = registry.cost_eur(model, u.input_tokens, u.output_tokens)
            store.add_usage(run_id, u.input_tokens, u.output_tokens, cost)
            audit.event("model_call", run_id, model=model["id"], tokens_in=u.input_tokens,
                        tokens_out=u.output_tokens, cost_eur=round(cost, 6), stop=response.stop_reason)
            blocks = [b.model_dump(mode="json", exclude_none=True) for b in response.content]
            step_n = store.save_step(run_id, "model_reply", blocks)       # save BEFORE acting

            if response.stop_reason != "tool_use":
                answer = "\n".join(b["text"] for b in blocks if b["type"] == "text")
                store.update_run(run_id, status="COMPLETED", message=answer)
                r = store.get_run(run_id)
                audit.event("run_finished", run_id, status="COMPLETED",
                            tokens_in=r["tokens_in"], tokens_out=r["tokens_out"], cost_eur=round(r["cost_eur"], 6))
                return

        results = []
        for b in blocks:
            if b["type"] != "tool_use":
                continue
            out = tool_runner.run(run, agent, step_n, b["name"], b.get("input") or {})
            if out.paused:
                return                  # the run waits in the database; the worker moves on
            results.append({"type": "tool_result", "tool_use_id": b["id"],
                            "content": out.text, "is_error": out.is_error})
        store.save_step(run_id, "tool_results", results)


def work_forever(stop: threading.Event) -> None:
    """One worker. In production: many workers, each claiming runs with SKIP LOCKED."""
    while not stop.is_set():
        run_id = store.next_runnable()
        if run_id is None:
            stop.wait(1.0)
            continue
        try:
            run_loop(run_id)
        except Exception as e:  # noqa: BLE001 - one bad run must not stop the worker
            traceback.print_exc()
            store.update_run(run_id, status="FAILED", message=f"{type(e).__name__}: {e}")
            audit.event("run_finished", run_id, status="FAILED", error=type(e).__name__)
        time.sleep(0.1)
