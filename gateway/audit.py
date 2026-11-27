"""Audit and cost log: METADATA ONLY.

Never write prompts, log text, code or issue bodies here. In production these
events go to OpenTelemetry; here they go to a JSONL file.
"""
import json
import time
from pathlib import Path

AUDIT_PATH = Path(__file__).parent / "data" / "audit.jsonl"


def event(name: str, run_id: int, **fields) -> None:
    AUDIT_PATH.parent.mkdir(exist_ok=True)
    record = {"ts": round(time.time(), 3), "event": name, "run": run_id, **fields}
    with AUDIT_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
