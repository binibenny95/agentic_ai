"""Registry: which agents exist (and their versions), and which models are approved.

In the real design this is a table filled by each team's CI. Here it's YAML files.
"""
from dataclasses import dataclass
from pathlib import Path

import yaml

HERE = Path(__file__).parent
AGENTS_DIR = HERE / "agents"


@dataclass(frozen=True)
class Agent:
    name: str
    version: int
    owner: str
    prompt: str          # the prompt text, with {repo} still to fill in
    tools: tuple[str, ...]
    needs: tuple[str, ...]
    max_steps: int
    max_cost_eur: float
    users: tuple[str, ...]


def _load_agents() -> dict[tuple[str, int], Agent]:
    agents = {}
    for path in AGENTS_DIR.glob("*.yaml"):
        d = yaml.safe_load(path.read_text(encoding="utf-8"))
        a = Agent(
            name=d["agent"], version=d["version"], owner=d["owner"],
            prompt=(AGENTS_DIR / d["prompt"]).read_text(encoding="utf-8"),
            tools=tuple(d["tools"]), needs=tuple(d["model"]["needs"]),
            max_steps=d["limits"]["max_steps"],
            max_cost_eur=float(d["limits"]["max_cost_per_run_eur"]),
            users=tuple(d.get("users", [])),
        )
        agents[(a.name, a.version)] = a
    return agents


AGENTS = _load_agents()


def latest(name: str) -> Agent | None:
    versions = [a for (n, _), a in AGENTS.items() if n == name]
    return max(versions, key=lambda a: a.version) if versions else None


def get(name: str, version: int) -> Agent:
    """A run always uses the version it started with (pinned)."""
    return AGENTS[(name, version)]


def cost_eur(model: dict, tokens_in: int, tokens_out: int) -> float:
    """Turn tokens into money, using the prices in the model registry."""
    return (tokens_in * model["price_in_eur_per_mtok"] + tokens_out * model["price_out_eur_per_mtok"]) / 1_000_000


def monthly_budget(user: str) -> tuple[float | None, float]:
    """(budget in EUR or None if the user has none, warn_at fraction). Read on every call."""
    d = yaml.safe_load((HERE / "budgets.yaml").read_text(encoding="utf-8")) or {}
    budget = (d.get("monthly_eur") or {}).get(user)
    return (None if budget is None else float(budget)), float(d.get("warn_at", 0.8))


def approved_models(needs: tuple[str, ...]) -> list[dict]:
    models = yaml.safe_load((HERE / "models.yaml").read_text(encoding="utf-8"))["models"]
    return [m for m in models
            if m["approved"] and m["active"] and set(needs) <= set(m["supports"])]
