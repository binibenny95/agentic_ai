# 7. Deep dive 2: Agent onboarding and developer experience

> **The principle:** the safe way must also be **the easy way**.
> If onboarding is slow or painful, teams keep building their own stacks, and the gateway's safety never reaches them.

**V1 goal:** a new team goes from idea to **a first run in the sandbox within one day**.

---

## 🛣️ The onboarding path

```mermaid
flowchart LR
    A["1️⃣ Write the<br/>agent definition"] --> B["2️⃣ Try it in<br/>the sandbox"]
    B --> C["3️⃣ Add a small<br/>test set"]
    C --> D{"4️⃣ Go to production"}
    D -- "read-only tools" --> E["✅ Automatic"]
    D -- "write tools" --> F["👀 Short review by<br/>the platform team"]
    E --> G["5️⃣ Live, with a<br/>ready-made dashboard"]
    F --> G
```

| Step | What the team does | What the gateway gives them |
| --- | --- | --- |
| 1️⃣ | Write a short agent definition file | A template and examples |
| 2️⃣ | Run the agent against the **sandbox** | Fake tools and test data. **No real writes possible.** |
| 3️⃣ | Add 10–30 example tasks as tests | A test runner that works in their CI |
| 4️⃣ | Ask for production | Read-only: automatic. Write tools: a short review. |
| 5️⃣ | Go live | A dashboard per agent: runs, errors, cost, approval rate |

---

## 📄 The agent definition

This one file is everything a team registers. The team says **what** it needs; the gateway decides **how**.

```yaml
agent: eng-support-agent
version: 3
owner: team-devex
prompt: prompts/support.md
model:
  needs: [tool_use]
  data: internal            # the gateway only picks models allowed for this
tools:
  - docs.search             # read
  - issues.read             # read
  - issues.create           # write → always needs approval
limits:
  max_steps: 15
  max_cost_per_run_eur: 0.50
```

- **Versioned:** every change creates a new version. Each run keeps the version it started with, so a run waiting for approval doesn't change underneath the employee.
- **Easy to review:** the platform team can see at a glance which tools an agent may use.
- **Easy to roll back:** if a new prompt is worse, switch back to the previous version.

---

## 🔌 How a team's app talks to the gateway

Three calls are enough for v1:

| Call | Purpose |
| --- | --- |
| `POST /runs` | Start a run: agent name + goal + the employee's login token |
| `GET /runs/{id}` | Status, steps so far, and the approval card when it's waiting |
| `POST /runs/{id}/approval` | Approve or reject |

A thin **Python SDK** wraps these calls. Teams **never** write provider-specific model code or call tools themselves.

---

## 🧰 Adding a new tool

Teams can bring their own tools, using one standard contract:

| The tool must declare | Why |
| --- | --- |
| name + input format | So the gateway can check the model's input |
| **read or write** | Decides whether approval is needed |
| accepts the employee's token | So permissions are kept |
| (for writes) a way to find a write by its key | So a timeout can be checked safely (see the runtime walkthrough) |

New **read** tools are added by the team. New **write** tools get a review.

---

## ✨ Developer experience: what makes it easy

In priority order for v1:

1. 🧪 **Sandbox:** try everything safely on day one.
2. 💬 **Clear errors:** *"denied: issues.create needs approval"* is far more useful than *"403 Forbidden"*.
3. 🔍 **Trace view per run:** each step, model, tool, rule decision and cost. Content is visible only to people allowed to see it.
4. 📘 **One golden-path tutorial**, plus office hours during the pilot.

---

## 💥 Failure cases

| Case | What I'd do |
| --- | --- |
| 🏃 **Teams bypass the gateway** because it's slower or limiting | Measure it: time to first run, latency the gateway adds, and how many teams still call models directly. Treat this as the main risk. |
| 🎒 A definition asks for **too many tools** ("just give us everything") | Write tools need review. A monthly report shows tools never used, so they can be removed. |
| 📉 A new prompt version makes the agent worse | Tests in CI catch some of it. Roll back to the previous version in one step. |
| 💔 A breaking change in the API or definition format | Version both. Support the old version for a fixed period and announce changes early. |
| 🐛 A team's own tool is unreliable | Contract tests before registration. Errors on the dashboard show which tool fails. |

---

## ⚖️ Trade-offs

| Decision | Alternative | Why this for v1 |
| --- | --- | --- |
| **A definition file**, gateway runs the loop | Teams write their own agent code | Easier to review, secure and pause/resume. Less flexible, which is fine for v1. |
| **One golden path** (Python SDK + HTTP) | Support every agent framework | Do one thing well. Add others based on what teams actually ask for. |
| **Self-service for reads, review for writes** | Review everything / review nothing | Fast where the risk is low, careful where it's high. |

---

## 🔭 What I'd change after the pilot

- Add a **TypeScript SDK** if teams ask for it.
- Allow tools exposed as **MCP servers** to plug into the Registry.
- If teams need custom logic, allow **custom steps** inside the gateway's loop, not a separate loop.
- Track **time to first run** for the second team. If it's more than a day, fix the docs and templates before adding features.
