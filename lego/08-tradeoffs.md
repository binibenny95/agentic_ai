# 8. Alternatives, trade-offs and open questions

> No single architecture is correct. These are the choices I made for **v1**, what I gave up, and what I still need to find out.

---

## ⚖️ Key decisions

| # | Decision | Alternative | Why this for v1 | What I give up |
| --- | --- | --- | --- | --- |
| 1 | 🛡️ **Gateway makes every model and tool call** | Teams call tools directly; the gateway only logs | Logging can't **stop** a bad write. Only being in the path can. | One more hop on every call |
| 2 | 🔁 **Gateway runs the agent loop** | Each team runs its own loop | Pause and resume is solved once, with all state in one place | Teams have less freedom |
| 3 | 💾 **Save each step in a normal database** | A workflow engine (e.g. Temporal) | Simple, and familiar to any team | More code of our own. Revisit if pause and resume logic gets complex. |
| 4 | 🔑 **Call tools with the employee's token** | One powerful gateway account | Each tool enforces the employee's own permissions | Depends on tools accepting user tokens |
| 5 | 🤖 **Rule-based model choice from the registry** | A smart or AI-based router | Easy to explain and audit | Possibly not the cheapest or best model every time |
| 6 | 🙈 **Logs hold metadata only** | Log everything | Logs don't become a copy of sensitive data | Harder debugging, so full content goes to a protected store for a short time |
| 7 | ✋ **Every write needs approval** | Only high-risk writes | Safe and simple | More clicks for employees |
| 8 | 🔄 **On a write timeout: check by key first; retry only if the tool supports idempotency keys, otherwise ask a person** | Always retry / never retry | No duplicates, and no lost work | Needs tools where we can search for the key; some timeouts need a person |
| 9 | 💸 **Hard cost limit per run, checked before each model call; budget per team** | Only show cost, no limits | A loop can't keep spending overnight, and cost is visible per team from day one | A useful run can be stopped (its steps are kept, so it can resume); can go over by one call |

---

## ✂️ Simplified or postponed

| Postponed | When it comes back |
| --- | --- |
| Code changes and other write tools | After *create issue* is proven safe |
| Agents running in the background with no user | When a team has a real need. This needs the workload identity designed further. |
| Multiple agents working together | When a use case needs it |
| Automatic undo of writes | Maybe never. Asking a person is safer. |
| Smart model routing | When pilot data shows cost or quality gains |
| TypeScript SDK, MCP tools | Based on what teams ask for |

---

## ❓ Open questions

| # | Question | Why it matters | Who can answer |
| --- | --- | --- | --- |
| 1 | Can we **search the issue tracker** for our write key (label or hidden field)? | Decides whether a timeout can be checked safely | Tool owners |
| 2 | Do all tools accept a **user-delegated token**? | If not, the gateway needs its own permission checks for that tool | Identity team, tool owners |
| 3 | **Which data may go to which provider and region?** | Decides which models are allowed per agent | Security and legal |
| 4 | **How long** may a run wait for approval? (I assumed 24 h) | Affects expiry, and how stale a proposal can get | Product teams, security |
| 5 | Where can **full content** be kept for debugging, and for how long? | Balances debugging against privacy | Security, data protection |
| 6 | **Who sets team budgets**, and who keeps model prices up to date in the registry? | Decides who is blocked when money runs out, and whether costs are correct | Finance, platform team, registry owners |
