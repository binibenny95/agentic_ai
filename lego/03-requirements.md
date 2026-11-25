# 3. Requirements

> What the gateway **must do** (functional), how **well** it must do it (non-functional), the **biggest risks**, and what v1 **leaves out**.

---

## ✅ Functional: what the gateway must do

| # | Requirement | Comes from |
| --- | --- | --- |
| F1 | 🚀 **Start a run** for a logged-in employee, with a goal and an agent name | Scenario step 1 |
| F2 | 🤖 **Pick a model** only from the approved, active models in the registry | Scenario step 2, model registry |
| F3 | 🔐 **Call tools as the user**, so the agent sees and does only what that employee can | Scenario steps 3–4, identity |
| F4 | ✋ **Pause before every write**, ask the employee, and **resume later** with the same agent, policy and tool versions | Scenario steps 6–7, approval |
| F5 | 🔄 **Never repeat a write**, even after a timeout or a retry | Reliability |
| F6 | 📊 **Record each run:** who, which model, which tools, which rules, approved or not, cost | Scenario step 8, governance |
| F7 | 🧩 **Let teams onboard** by registering their agent and the tools it may use | "Foundation for other teams" |

---

## 📏 Non-functional: how well it must do it

The v1 targets are my assumptions, to be checked in the pilot.

| Quality | V1 target |
| --- | --- |
| 🔐 **Security** | Never exceed the employee's permissions. No secrets in prompts or logs. |
| ✍️ **Write safety** | Zero duplicate writes. Every write approved and recorded. |
| 💾 **Durability** | A run survives a gateway restart and can wait hours for approval. |
| 🔍 **Auditability** | Every run can be traced from start to end. |
| 🙈 **Log privacy** | Logs hold metadata only (ids, model, tool names, timings, cost). Content is kept separately with access control. |
| 💰 **Cost** | Cost visible per team and per agent. Each run has a cost limit. |
| ⚡ **Latency** | The gateway adds little compared with the model's own time. |
| 🟢 **Availability** | Business-hours service, about 99.5% for v1. |

---

## ⚠️ Top 3 risks I designed around

| # | Risk | Example | Main defence |
| --- | --- | --- | --- |
| 1 | 🔓 **Permission leak** | The agent reads a doc the employee isn't allowed to see | Every tool call uses the employee's own token (F3) |
| 2 | 👯 **Duplicate write** | A timeout, then a retry, and two issues get created | Approval plus a "never repeat a write" check (F4, F5) |
| 3 | 📜 **Sensitive data in logs** | Prompts and documents copied into the monitoring tool | Metadata-only logs (log privacy) |

---

## 🚫 Out of scope for v1

| Left out | Why |
| --- | --- |
| Code changes and other write tools | Make one write (*create issue*) safe first |
| Agents running in the background with no user | Every v1 run starts with a logged-in employee |
| Multiple agents working together | Not needed for the pilot |
| Automatic undo of writes | Risky. V1 stops and asks a person instead. |
| Smart, learned model routing | Simple rules from the registry are easier to explain and audit |

> **The v1 scope in one sentence:** one pilot agent, read tools plus one safe write, every call through the gateway.
