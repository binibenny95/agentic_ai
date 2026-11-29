"""Run store: all run state lives here, never in a worker's memory.

SQLite stands in for PostgreSQL. The four tables are the ones from the design doc:
runs, steps, approvals, writes. (Agents and tools live in the registry files.)
"""
import json
import sqlite3
import time
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "gateway.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user TEXT, agent TEXT, agent_version INTEGER, repo TEXT, goal TEXT,
    model TEXT, status TEXT, message TEXT,
    tokens_in INTEGER DEFAULT 0, tokens_out INTEGER DEFAULT 0, cost_eur REAL DEFAULT 0,
    created_at REAL, updated_at REAL
);
CREATE TABLE IF NOT EXISTS steps (
    run_id INTEGER, n INTEGER, kind TEXT, content TEXT, created_at REAL,
    PRIMARY KEY (run_id, n)
);
CREATE TABLE IF NOT EXISTS approvals (
    key TEXT PRIMARY KEY, run_id INTEGER, tool TEXT, args TEXT, fingerprint TEXT,
    status TEXT, expires_at REAL, decided_by TEXT, decided_at REAL, used INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS writes (
    key TEXT PRIMARY KEY, run_id INTEGER, status TEXT, result TEXT, updated_at REAL
);
"""
# Start at 881 so run ids don't look like CI build ids (matches the deck).
SEED = "INSERT OR IGNORE INTO sqlite_sequence (name, seq) VALUES ('runs', 880)"


def _db() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(exist_ok=True)
    con = sqlite3.connect(DB_PATH, timeout=10, isolation_level=None)  # autocommit: each call is saved at once
    con.row_factory = sqlite3.Row
    return con


def init() -> None:
    with _db() as con:
        con.executescript(SCHEMA)
        cols = [r["name"] for r in con.execute("PRAGMA table_info(runs)")]
        if "cost_eur" not in cols:  # database made before cost tracking existed
            con.execute("ALTER TABLE runs ADD COLUMN cost_eur REAL DEFAULT 0")
        if not con.execute("SELECT 1 FROM sqlite_sequence WHERE name='runs'").fetchone():
            con.execute(SEED)


# --- runs ------------------------------------------------------------------

def create_run(user: str, agent: str, version: int, repo: str, goal: str) -> int:
    now = time.time()
    with _db() as con:
        cur = con.execute(
            "INSERT INTO runs (user, agent, agent_version, repo, goal, status, created_at, updated_at) "
            "VALUES (?, ?, ?, ?, ?, 'RUNNING', ?, ?)", (user, agent, version, repo, goal, now, now))
        return cur.lastrowid


def month_usage(user: str) -> dict:
    """This employee's runs, tokens and cost since the 1st of this month (local time)."""
    t = time.localtime()
    month_start = time.mktime((t.tm_year, t.tm_mon, 1, 0, 0, 0, 0, 0, -1))
    with _db() as con:
        row = con.execute("SELECT COUNT(*) AS runs, COALESCE(SUM(tokens_in), 0) AS tokens_in, "
                          "COALESCE(SUM(tokens_out), 0) AS tokens_out, COALESCE(SUM(cost_eur), 0) AS cost_eur "
                          "FROM runs WHERE user = ? AND created_at >= ?", (user, month_start)).fetchone()
    return {"month": time.strftime("%Y-%m", t), **dict(row)}


def month_cost_eur(user: str) -> float:
    return month_usage(user)["cost_eur"]


def get_run(run_id: int) -> dict | None:
    with _db() as con:
        row = con.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()
    return dict(row) if row else None


def next_runnable() -> int | None:
    """The runs table is the work queue. (Postgres: FOR UPDATE SKIP LOCKED.)"""
    with _db() as con:
        row = con.execute("SELECT id FROM runs WHERE status = 'RUNNING' ORDER BY id LIMIT 1").fetchone()
    return row["id"] if row else None


def update_run(run_id: int, **fields) -> None:
    fields["updated_at"] = time.time()
    cols = ", ".join(f"{k} = ?" for k in fields)
    with _db() as con:
        con.execute(f"UPDATE runs SET {cols} WHERE id = ?", (*fields.values(), run_id))


def add_usage(run_id: int, tokens_in: int, tokens_out: int, cost_eur: float) -> None:
    with _db() as con:
        con.execute("UPDATE runs SET tokens_in = tokens_in + ?, tokens_out = tokens_out + ?, "
                    "cost_eur = cost_eur + ? WHERE id = ?", (tokens_in, tokens_out, cost_eur, run_id))


# --- steps: the agent's memory, rebuilt on every resume ----------------------

def save_step(run_id: int, kind: str, content) -> int:
    with _db() as con:
        n = con.execute("SELECT COALESCE(MAX(n), 0) + 1 FROM steps WHERE run_id = ?", (run_id,)).fetchone()[0]
        con.execute("INSERT INTO steps VALUES (?, ?, ?, ?, ?)", (run_id, n, kind, json.dumps(content), time.time()))
    return n


def load_steps(run_id: int) -> list[dict]:
    with _db() as con:
        rows = con.execute("SELECT * FROM steps WHERE run_id = ? ORDER BY n", (run_id,)).fetchall()
    return [{**dict(r), "content": json.loads(r["content"])} for r in rows]


# --- approvals -------------------------------------------------------------

def create_approval(key: str, run_id: int, tool: str, args: dict, fingerprint: str, ttl_s: float) -> None:
    with _db() as con:
        con.execute("INSERT INTO approvals (key, run_id, tool, args, fingerprint, status, expires_at) "
                    "VALUES (?, ?, ?, ?, ?, 'PENDING', ?)",
                    (key, run_id, tool, json.dumps(args), fingerprint, time.time() + ttl_s))


def get_approval(key: str) -> dict | None:
    with _db() as con:
        row = con.execute("SELECT * FROM approvals WHERE key = ?", (key,)).fetchone()
    return dict(row) if row else None


def pending_approval(run_id: int) -> dict | None:
    with _db() as con:
        row = con.execute("SELECT * FROM approvals WHERE run_id = ? AND status = 'PENDING'", (run_id,)).fetchone()
    return dict(row) if row else None


def decide_approval(key: str, approved: bool, user: str) -> None:
    with _db() as con:
        con.execute("UPDATE approvals SET status = ?, decided_by = ?, decided_at = ? WHERE key = ?",
                    ("APPROVED" if approved else "REJECTED", user, time.time(), key))


def mark_approval_used(key: str) -> None:
    with _db() as con:
        con.execute("UPDATE approvals SET used = 1 WHERE key = ?", (key,))


# --- writes: the record that stops a write from happening twice --------------

def get_write(key: str) -> dict | None:
    with _db() as con:
        row = con.execute("SELECT * FROM writes WHERE key = ?", (key,)).fetchone()
    return dict(row) if row else None


def save_write(key: str, run_id: int, status: str, result: str | None = None) -> None:
    with _db() as con:
        con.execute("INSERT INTO writes VALUES (?, ?, ?, ?, ?) "
                    "ON CONFLICT(key) DO UPDATE SET status = excluded.status, result = excluded.result, "
                    "updated_at = excluded.updated_at", (key, run_id, status, result, time.time()))


def all_rows(run_id: int) -> dict:
    """Everything saved for one run (for `python -m gateway show`)."""
    with _db() as con:
        return {
            "approvals": [dict(r) for r in con.execute("SELECT * FROM approvals WHERE run_id = ?", (run_id,))],
            "writes": [dict(r) for r in con.execute("SELECT * FROM writes WHERE run_id = ?", (run_id,))],
        }
