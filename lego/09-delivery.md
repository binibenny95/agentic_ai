# 9. Delivery and validation plan

> **Start narrow, prove it is safe, then widen.**
> One pilot agent in about 3 months. Each phase ends with a clear test it must pass.

---

## 🗓️ Four phases

```mermaid
flowchart LR
    P1["🧱 Phase 1<br/>Weeks 1–3<br/>Foundations"] --> P2["✍️ Phase 2<br/>Weeks 4–7<br/>Safe writes"]
    P2 --> P3["🧪 Phase 3<br/>Weeks 8–11<br/>Pilot"]
    P3 --> P4["👥 Phase 4<br/>Weeks 12–14<br/>Second team"]
```

| Phase | What we build | ✅ Done when |
| --- | --- | --- |
| 🧱 **1. Foundations** | API, run engine + run store, model router (one provider), tool runner with two **read** tools, audit log, **cost per run + per-run limit** | A read-only agent runs from start to end in the sandbox, and stops at its cost limit |
| ✍️ **2. Safe writes** | Approval flow, write record + key, timeout check for *create issue*, second model provider | **Zero duplicate issues** across 1,000 injected timeouts and crashes |
| 🧪 **3. Pilot** | The triage agent with one real team, behind a feature flag; **team budget + 80% alert** | The team uses it every week, no security incidents, cost per run known, and we understand why proposals get rejected |
| 👥 **4. Second team** | Onboard a different agent using only the docs and the SDK | First sandbox run **within one day**, with **no gateway code changes** |

**Why this order:** reads are low-risk, so they come first. Writes are the biggest risk, so they're proven in a test setting **before** real users touch them.

---

## 🧪 How we validate it

| Test | What it proves |
| --- | --- |
| Unit tests for every status change | Runs move only between allowed statuses |
| Fault-injection tests: kill workers, make writes time out, deliver steps twice | No lost runs, **no duplicate writes** |
| Contract tests per tool | Each tool behaves as it declared (input, read/write, key search) |
| Security review + prompt-injection tests | The agent can't exceed the employee's permissions |
| Each team's test set in CI | The agent's answers stay good across versions |

---

## 📊 Pilot metrics

| Metric | Target / why |
| --- | --- |
| 👯 Duplicate writes | **0**. This one is non-negotiable. |
| ✅ Runs completed successfully | Rising week by week |
| ✋ Approval vs rejection rate | High rejections mean agent quality problems |
| ⚡ Latency added by the gateway | Small compared with model time |
| 💰 Cost per run | Within the agent's limit; runs stopped by the limit are rare and explainable |
| 🏦 Cost per team | Within budget; no team blocked without an 80% warning first |
| ⏱️ Time to first run (new team) | Under one day |

---

## 🛠️ Operating the gateway

**Alerts on:**

- runs stuck in `NEEDS_ATTENTION` or `WAITING_FOR_APPROVAL` too long
- error rate per model provider and per tool
- cost close to a team's budget
- latency added by the gateway

**Dashboards:** one for the platform team (overall health) and one per agent (for the owning team).

**On-call:** business hours in v1, matching the availability target.

---

## 🔄 Evolving it

- **Versioned API and agent definitions.** Old versions are supported for a fixed period.
- **A model is retired in the registry:** the router stops choosing it, and the owning teams get an alert.
- **Learn from the pilot:** approval rates, error patterns and costs decide what comes next (auto-approve for safe writes, more tools, smarter routing).
