# 1. The problem

> **In one sentence:** give every team one safe, shared way to run agents, so security, approvals, reliability and monitoring are solved **once** instead of by every team.

---

## 😟 Today: every team builds its own stack

```mermaid
flowchart LR
    A[Team A] --> SA["Own stack<br/>models · tools · auth · retries · logs"] --> T[(Models +<br/>enterprise tools)]
    B[Team B] --> SB["Own stack<br/>different controls"] --> T
    C[Team C] --> SC["Own stack<br/>another integration"] --> T
```

| Problem | What it means |
| --- | --- |
| 🔁 **Duplication** | The same work is done many times |
| 🧩 **Inconsistent controls** | Each team follows different security rules |
| ⚠️ **Operational risk** | No one sees the full picture of what agents are doing |

---

## 🎯 What the company wants: one shared gateway

```mermaid
flowchart LR
    A[Team A agent] --> G
    B[Team B agent] --> G
    C[Team C agent] --> G
    G["🛡️ Agent Execution Gateway<br/>models · tools · identity · approval · retries · monitoring"] --> T[(Models +<br/>enterprise tools)]
```

Teams focus on **what their agent does**. The gateway takes care of **the common, risky parts**.

---

## 🛠️ The example agent: engineering support

```mermaid
flowchart TD
    S1["1️⃣ Employee logs in and gives a goal"] --> S2["2️⃣ Pick an approved model"]
    S2 --> S3["3️⃣ Search docs<br/>(only what the employee can see)"]
    S3 --> S4["4️⃣ Read from the issue tracker"]
    S4 --> S5["5️⃣ Prepare a proposed issue or code change"]
    S5 --> S6{"6️⃣ Employee approves?"}
    S6 -- "✅ Yes (minutes or hours later)" --> S7["7️⃣ Resume and do the write"]
    S6 -- "❌ No" --> X["Stop, nothing written"]
    S7 --> S8["8️⃣ Record what it did and why"]
    X --> S8
```

---

## 📏 Rules the design must follow

| Area | In plain words |
| --- | --- |
| 🤖 **Models** | Use more than one provider. Teams don't deal with each provider's API. Use **only models that are active and approved** in the registry. |
| 🔐 **Tools and identity** | The agent **never does more than the employee** can. Keep "acting as the user" separate from "acting as the system". |
| ✋ **Approval** | Pause for minutes or hours. On resume, use the **same agent, policy and tool versions**. |
| 🔄 **Reliability** | Calls can fail, time out or return bad output. A message may arrive twice, but **a write must never happen twice**. Plan for half-finished work. |
| 📊 **Governance** | Record who started it, which model and tools were used, which rules applied, whether it was approved, and the cost and quality. **Logs must not become a copy of secrets.** |

---

## 🎤 What to present

| # | Item |
| --- | --- |
| 1 | Assumptions |
| 2 | The most important requirements |
| 3 | An architecture diagram with trust boundaries |
| 4 | One end-to-end run, including **a write that times out when it may already have happened** |
| 5 | Two deep dives, chosen from the list of 9 |
| 6 | Alternatives, trade-offs and open questions |
| 7 | A delivery and validation plan |

---

## 💡 The key hint

> *"Your reasoning matters more than the number of components in your diagram."*

Keep the design **small and clear**. A design you can explain well beats a big one.
