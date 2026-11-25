# 6. Deep dive 1: Human approval

> **The principle:** the employee approves the **exact action**, not a summary written by the model.
> One approval = one action, once, for a limited time.

---

## 🚦 When is approval needed?

Each tool declares in the **Registry** whether it reads or writes. The rule for v1 is simple:

| Tool type | Example | Approval? |
| --- | --- | --- |
| 📖 Read | search docs, read an issue | ❌ No |
| ✍️ Write | create issue | ✅ **Always** |

This is a **gateway rule**. No team can switch it off for its agent.

---

## 👀 What the employee sees

```text
┌──────────────────────────────────────────────────────┐
│  ✋ The support agent wants to create an issue       │
│                                                      │
│  Where:   project BUILD-TOOLS                        │
│  Title:   Build X fails on main: missing env var     │
│  Body:    (full text, exactly as it will be sent)    │
│                                                      │
│  ℹ️ Agent's reason (written by the AI):              │
│     "The log shows CONFIG_PATH is not set..."        │
│                                                      │
│  Expires in 23 h            [ Reject ]  [ Approve ]  │
└──────────────────────────────────────────────────────┘
```

- The fields shown are **the real tool input**, not the model's description of it.
- The agent's reason is **clearly marked as AI text**. It's helpful, but it isn't what gets approved.
- The **team's app shows the card**. The **gateway owns the rules and the record**.

---

## 💾 The approval record

| Field | Why |
| --- | --- |
| run id + step | Which run and which step it belongs to |
| **action fingerprint** (a hash of tool + exact input) | If anything in the action changes, the approval no longer matches |
| approver, time, decision | Audit: who approved what, and when |
| expiry | Old approvals can't be used later |
| used: yes/no | One approval, one write |

---

## 🔄 Approve and resume: the checks

```mermaid
flowchart TD
    A["👤 Employee clicks Approve<br/>(with a fresh login token)"] --> B{"Is this the employee<br/>who started the run?"}
    B -- No --> X1["❌ Refuse"]
    B -- Yes --> C{"Not expired?<br/>Not already used?"}
    C -- No --> X2["❌ Refuse, tell the employee"]
    C -- Yes --> D{"Fingerprint matches<br/>the saved action?"}
    D -- No --> X3["❌ Refuse, needs new approval"]
    D -- Yes --> E["Save approval,<br/>resume with the SAME agent,<br/>policy and tool versions"]
    E --> F["Tool call with the fresh token:<br/>the tool re-checks permissions"]
```

**Keeping the right context:** the run saved the agent version, policy version and tool versions when it started. On resume the gateway uses **those versions**, not the latest ones. If a team ships agent v4 during the wait, a run started on v3 still finishes on v3.

---

## 💥 Failure cases

| Case | What happens |
| --- | --- |
| 🖱️ Employee double-clicks Approve | The second click finds the approval already used. Nothing happens. |
| ⌛ Approves after expiry | Refused. The run is already closed; nothing is written. |
| 🔒 Permissions removed overnight | The tool call uses the fresh token, so the **tool itself refuses**. The run tells the employee why. |
| 👥 A colleague tries to approve | Refused. In v1 only the employee who started the run can approve. |
| ✏️ Something changes the action after approval | The fingerprint no longer matches, so a new approval is needed. |
| 💉 The issue body contains injected text from a document | The employee sees the **exact** body before approving, so nothing hidden gets written. |
| 🗑️ The tool is disabled in the Registry during the wait | Resume checks the tool is still enabled. If not, the run stops and nothing is written. |
| 😴 Employee never answers | The run expires. Nothing is written. |

---

## ⚖️ Trade-offs

| Decision | Alternative | Why this for v1 |
| --- | --- | --- |
| **Every write needs approval** | Only "high-risk" writes | Safer and simple. Costs some clicks. Adjust after the pilot using real data. |
| **Gateway owns approval** | Each team builds its own | A safety control should be the same for everyone. Teams still design how the card looks. |
| **Resume on the pinned versions** | Always use the latest versions | Predictable: the run finishes as it started. A fix shipped during the wait doesn't apply to runs already waiting. |
| **Only the initiating employee approves** | Team leads or a group can approve | Simplest, and the permissions match the person. Add other approvers later if needed. |

---

## 🔭 What I'd change after the pilot

- If an action type is **approved nearly 100% of the time**, consider making it auto-approve. Approval rate is the signal.
- If some writes are **rejected often**, that tells the team the agent's quality is low. Approval data doubles as a **quality signal**.
- Add **"approve by team lead"** for higher-risk tools, such as code changes.
