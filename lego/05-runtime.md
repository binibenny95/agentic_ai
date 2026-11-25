# 5. End-to-end run

> **The rule behind it all:** save each step **before** acting on it.
> Then a crash, a retry or a long wait for approval never loses work and never repeats a write.

**The example goal:** an engineer asks the support agent:
*"Build X fails on main. Find the cause and open an issue with a fix proposal."*

---

## 🚦 Run statuses

```mermaid
stateDiagram-v2
    [*] --> RUNNING: employee starts a run
    RUNNING --> WAITING_FOR_APPROVAL: model proposes a write
    WAITING_FOR_APPROVAL --> RUNNING: employee approves
    WAITING_FOR_APPROVAL --> COMPLETED: rejected or expired (nothing written)
    RUNNING --> COMPLETED: model gives final answer
    RUNNING --> FAILED: error that can't be fixed
    RUNNING --> NEEDS_ATTENTION: write result unknown
    NEEDS_ATTENTION --> RUNNING: check finds the answer
    COMPLETED --> [*]
    FAILED --> [*]
```

---

## ✅ The happy path

```mermaid
sequenceDiagram
    autonumber
    actor E as 👤 Employee
    participant G as 🛡️ Gateway
    participant DB as 💾 Run store
    participant M as ☁️ Model
    participant T as 🗂️ Tools

    E->>G: goal + login token
    G->>DB: create run (RUNNING)
    G->>M: goal + tool list
    M-->>G: "search docs"
    G->>T: search docs (employee's token)
    T-->>G: results
    G->>DB: save step
    G->>M: results
    M-->>G: "create issue: title, body"
    G->>DB: save proposal (WAITING_FOR_APPROVAL)
    G-->>E: "Approve this issue?"
    Note over G,DB: Nothing is in memory.<br/>The run waits only in the database.
    E->>G: approve (minutes or hours later)
    G->>DB: save approval, write record PENDING
    G->>T: create issue (employee's token + key)
    T-->>G: issue #42
    G->>DB: write DONE, run COMPLETED
    G-->>E: answer + link to issue #42
```

### What is saved at each step

| # | What happens | 💾 Saved |
| --- | --- | --- |
| 1 | **Start.** The API checks the login token and the run engine creates the run. | run id, employee, agent name **+ version**, policy version, status `RUNNING` |
| 2 | **Pick a model.** The router asks the Model Registry for active, approved models with tool use that are allowed for internal data. | model + version, and why it was picked |
| 3 | **Read docs and issues.** The tool runner sees a read (allowed) and calls the tools **with the employee's token**. | each step: tool, input, result |
| 4 | **Propose a write.** The model asks for `create_issue`. The tool runner checks the input format: it's a write, so it needs approval. | the **exact** proposed issue, status `WAITING_FOR_APPROVAL`, expiry (e.g. 24 h) |
| 5 | **Wait.** No worker is held. The run lives only in the database. | — |
| 6 | **Approve.** The employee sees exactly what will be created and approves. **The approve click brings a fresh login token**, so an expired token isn't a problem. | who approved, when, what they saw |
| 7 | **Resume.** Load the run with the **same agent, policy and tool versions**. | — |
| 8 | **Write.** Save a write record **before** calling, then create the issue with a key. | write record `PENDING`, then `DONE` + issue id |
| 9 | **Finish.** The model answers with the link. | status `COMPLETED`, cost per step |

**The write key** = `run id + step number`, for example `run-123-step-4`.
It's the same every time that step runs, so a retry can recognise its own earlier attempt. The key is also put into the issue (for example as a hidden line or a label), so we can search for it later.

---

## 💥 The failure: create issue times out

The call to the issue tracker times out. **The issue may or may not have been created.**
The gateway decides what happens next with fixed rules. **The model doesn't decide.**

```mermaid
flowchart TD
    A["⏱️ create_issue times out"] --> B["Mark the write UNKNOWN<br/>(not failed)"]
    B --> C{"Search the tracker<br/>for key run-123-step-4"}
    C -- "✅ Found" --> D["Mark DONE, save issue id,<br/>continue. No duplicate."]
    C -- "❌ Not found<br/>(checked twice, a short time apart)" --> E["Retry once<br/>with the same key"]
    C -- "❓ Can't check<br/>(tracker down)" --> F["NEEDS_ATTENTION<br/>Tell the employee:<br/>'This issue may exist. Please check.'"]
    F --> G["A background job checks again later"]
```

| Step | Why |
| --- | --- |
| Mark **UNKNOWN**, not failed | "Failed" would invite a blind retry, and a blind retry could create a duplicate. |
| **Search for the key** first | The key in the issue tells us if the first attempt actually worked. |
| **Check twice** before retrying | Search results can lag a few seconds behind, so one "not found" isn't proof. |
| **Retry with the same key** | The retry can be recognised as the same write. |
| **Ask a person** if we can't tell | We accept an interruption to avoid a duplicate. |

🔑 **The background job** is a good example of the gateway's **own identity**. No employee is present, so it uses read-only access that is only allowed to look for the gateway's own keys.

---

## ⚠️ Other failures, in one line each

| Failure | What the gateway does |
| --- | --- |
| 🤖 Model times out or is rate-limited | Wait and retry, then switch to another approved model |
| 🧾 Model sends bad tool input | Send the error back to the model once, then fail the step clearly |
| 📖 A read tool times out | Retry a few times. Reads are safe to repeat. |
| 💀 Gateway crashes mid-run | Another worker continues from the last saved step. The write record stops a repeat. |
| ❌ Employee rejects | Tell the model "rejected"; it finishes without writing |
| ⌛ Approval never comes | The run expires. Nothing is written. |
