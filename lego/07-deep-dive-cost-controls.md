# 7. Deep dive 2: Cost controls

> **The principle:** the team **declares** a limit; the gateway **enforces** it.
> Cost is visible per run, per agent and per team, and no run or team can spend more than it was given.

**The example:** Anna's triage run (run 881) costs **under one cent**. That's the measured number from running the triage agent with Haiku: 25–50k input tokens per run.

---

## 💸 Why cost needs a gateway

On a laptop (doc 13, problem 13), cost is invisible:

- Each team uses its **own API key**, so the bills are spread out and nobody sees the total.
- Tokens are only **printed**. There's no record per team or agent.
- There's **no hard stop**. An agent stuck in a loop, or a prompt that starts reading huge logs, keeps spending until someone notices.

One run costs very little. **Thousands of runs a day, from 20 teams, with no limits** is how a surprise bill happens.

---

## 🪜 Three levels of control

```mermaid
flowchart LR
    T["🏢 Per team<br/>monthly budget<br/><i>checked by the API<br/>when a run starts</i>"] --> R["🔁 Per run<br/>€ limit in the agent file<br/><i>checked by the run engine<br/>before every model call</i>"]
    R --> C["🤖 Per call<br/>token caps, trimmed tool output<br/><i>set by the model router<br/>and the tools</i>"]
```

| Level | What it limits | Checked by | When | In my demo |
| --- | --- | --- | --- | --- |
| 1️⃣ **Per call** | Output tokens per model call; tool output size (logs trimmed to the last 12,000 characters); low effort setting | Model router, tools | On every call | ✅ Built |
| 2️⃣ **Per run** | Total € for one run (`max_cost_per_run_eur: 0.10`), plus `max_steps: 15` | Run engine | **Before** every model call | ✅ Built |
| 3️⃣ **Per team** | Total € per team per month (e.g. €50) | API | When a run **starts** | ⬜ Designed |

---

## ⚙️ How it works, with Anna's run

### Prices come from the model registry
Each approved model in the registry has a price per million input tokens and per million output tokens. The gateway never hard-codes prices. When a provider changes its prices, the registry is updated once, for everyone.

### Every model call is turned into money
After each call, the run engine takes the token counts from the provider's answer, turns them into € with the registry prices, and adds them to the run. The **audit log** records model, tokens and € per call: metadata only.

### The per-run limit is checked before each call
- Anna's team wrote `max_cost_per_run_eur: 0.10` in the agent file. That's about 10× what a normal run costs.
- Before asking the model again, the run engine checks: *has run 881 already spent €0.10?*
- **Why before, not after:** money already spent can't be taken back. Checking before the next call is the earliest point where we can stop.
- If the limit is reached, the run stops as `FAILED: Cost limit reached`, with the reason in the audit log. **Its saved steps are kept.**

### The team budget is checked when a run starts
- A budget table holds each team's monthly amount.
- When Anna clicks Triage, the API adds up her team's cost for this month. If the budget is used up, it refuses the run with a clear message: *"team-brick-app has used its €50 budget for November."*
- At **80%**, the gateway sends a `budget_warning` event, and an alert goes to the team, so they hear about it before they're blocked.

### Who sees what
| Who | Sees |
| --- | --- |
| **Anna** | The cost of her run, in her app |
| **Her team** | Cost per agent, per day, against the budget, on their dashboard |
| **The platform team** | Cost per team and per model, and which agents are close to their limits |

---

## 💰 Where money is saved without anyone trying

- **The cheapest approved model first.** The router picks the cheapest model that meets the agent's needs.
- **Saved steps.** A crash, a restart or a long wait for approval never repeats work that's already paid for. On the laptop, a crash meant paying for the whole run again.
- **Trimmed tool output.** A 2 MB build log doesn't go to the model; the last 12,000 characters do, which is where the error usually is.

---

## 💥 Failure cases

| Case | What happens |
| --- | --- |
| 🔁 **The agent loops** (keeps calling the same tool) | `max_steps` or the € limit stops it, whichever comes first |
| 📈 **One call is bigger than expected** | The run can go over its limit by **at most one call**, because a call's cost is only known after it's made. The per-call output cap keeps that small. |
| ✋ **The budget runs out while a run waits for approval** | Let it finish: its reads are already paid for, and finishing costs one small call. Only **new** runs are blocked. |
| 🛑 **A useful run hits its limit** | It stops with its steps kept. A person can raise the limit and resume it, without paying again for what's done. |
| 💲 **The provider changes its prices** | Update the registry once. Past runs keep the cost recorded at the time. |
| 🙈 **A team sets no limit** | Not allowed: the definition must have a limit, or it isn't registered. The platform sets a default maximum. |

---

## ⚖️ Trade-offs

| Decision | Alternative | Why this for v1 |
| --- | --- | --- |
| **Hard stop per run** | Only warnings | A loop must not keep spending overnight. The run's steps are kept, so stopping loses little. |
| **Check before each model call** | Estimate the cost up front | Simple and exact. Up-front estimates of agent runs are unreliable, because you don't know how many steps it will take. |
| **Warn at 80%, then block new runs** | Block straight away | Teams get time to react before their agent stops working. |
| **Limits in the team's definition file** | Set centrally by the platform team | The team knows its agent best. The platform still sets a maximum. |

---

## 🔭 What I'd change after the pilot

- **Set limits from real data:** for example 2× the 95th-percentile cost per run of each agent.
- **Prompt caching** for the long system prompt and tool list, which are the same on every call.
- **Cheaper models for easy steps**, once pilot data shows quality stays good.
- **Show cost on the approval card**, so a person approving a write also sees what the run cost so far.

---

## 🧪 See it in the demo

The per-call and per-run levels are built in [gateway/](../gateway/README.md):

- Prices: [gateway/models.yaml](../gateway/models.yaml) (example values; copy the real ones from the provider's price list)
- The limit: `max_cost_per_run_eur` in [ci-triage-agent.yaml](../gateway/agents/ci-triage-agent.yaml)
- The check: before each model call in [worker.py](../gateway/worker.py)
- The proof: `python -m gateway.selftest`, case **F**. With a limit smaller than one call, the run makes exactly one call and then stops. No approval is asked and nothing is written.
