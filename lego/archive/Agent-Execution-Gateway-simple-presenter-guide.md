# Presenter guide — One Gateway. Safer Agent Work.

**Target length:** about 18 minutes. Aim for a clear explanation, not memorized wording. Each slide has one takeaway and a suggested bridge.

## 1 — One gateway. Safer agent work. (45 sec)

**Say:** I’m proposing a small first release of a shared execution gateway. The main idea is to put identity, approval and recovery in one path that every agent uses.

**Bridge:** Why does that shared path matter?

## 2 — Teams keep rebuilding the same plumbing (1 min 15 sec)

**Say:** Teams can move quickly with their own stacks, but each one has to solve model access, tools, authentication, retries and monitoring. That creates repeated effort and different safety behavior. A gateway gives teams one managed execution path while leaving the agent’s job with the product team.

**Bridge:** I’ll keep the initial scope small enough to prove that path.

## 3 — Start with one employee and one safe write (1 min 15 sec)

**Say:** The pilot is interactive and employee-initiated. It can read documentation and issue data, then propose an issue. Issue creation is the only v1 write, and every write requires approval. I assume SSO exists and tools can accept delegated employee tokens. Code changes and unattended runs are deferred.

**Bridge:** With that boundary set, here’s where the control point sits.

## 4 — Put the gateway in the path of every action (2 min)

**Say:** The product team registers an agent definition: its prompt, required tools and limits. The gateway runs the loop, routes to an eligible model, checks tool calls, pauses for approval, and saves run state. The model registry and enterprise tools remain outside the gateway, behind explicit boundaries. No team should be able to bypass the tool runner for a write.

**Bridge:** The architecture becomes easier to evaluate through one run.

## 5 — A run is a sequence of saved decisions (1 min 45 sec)

**Say:** A run starts with the employee and goal. The router picks an allowed model. Reads use the employee’s authorization. Before a write, the gateway saves the exact proposed action and waits. After approval, it resumes and records the write outcome. State is durable, so a worker doesn’t need to stay alive during the approval wait.

**Bridge:** Model choice and run records also need clear rules.

## 6 — Select models by policy, not by guesswork (1 min 30 sec)

**Say:** The registry filters out inactive or unapproved models first. The router then checks task capability, data and region restrictions, and run limits for cost, latency and context. The run record captures the chosen model, tools, policy decisions, approval, cost and feedback. Logs should default to metadata; any content retained for debugging needs separate access controls and a retention decision.

**Bridge:** The hardest recovery case is when a write response disappears.

## 7 — Deep dive 1: A timeout is an unknown outcome (2 min 15 sec)

**Say:** A timeout doesn’t tell us whether the issue was created. Before sending a write, save its action and a stable key. If the call times out, mark it unknown and look up that key. If found, record success. Retry only when the target can safely deduplicate the key and we can establish the earlier write is absent. If uncertainty remains, stop for human reconciliation. A searchable label alone may not prevent two writes, so the tool contract must provide a real deduplication guarantee or the gateway must not retry automatically.

**Bridge:** The other deep dive is whose permissions apply to those calls.

## 8 — Deep dive 2: Permissions travel with the employee (1 min 45 sec)

**Say:** User-delegated identity is for reading or writing employee data. The target system checks the employee’s current permissions. Workload identity is for platform work such as model calls, run storage and audit; it must not become a broad substitute for employee access. On resume, verify the approver and reacquire fresh user authorization. If access was removed, stop safely.

**Bridge:** Teams are more likely to use these controls if onboarding is straightforward.

## 9 — Make the safe path the easiest path (1 min 15 sec)

**Say:** Teams define what they need, test against a sandbox, add sample tasks and tool contracts, then release through a clear gate. Read-only tools can be simple to onboard; write tools get a review. A first sandbox run within a working day is a useful pilot target.

**Bridge:** Adoption and safety both depend on seeing what happens in production.

## 10 — Operate the gateway as a product (1 min 30 sec)

**Say:** Operators need run health, stuck-run alerts, model and tool error rates, and gateway latency. Safety signals include duplicate writes, permission denials and approval outcomes. Owners also need cost and quality signals tied to an agent version. Keep content out of ordinary logs and decide where any retained content lives before the pilot.

**Bridge:** These choices have costs, so I’ll make the trade-offs explicit.

## 11 — Be clear about what v1 gives up (1 min 15 sec)

**Say:** Requiring approval for every write adds friction, but it gives one consistent rule while evidence is limited. Database checkpoints keep the first release small; we can move to a workflow engine if state handling grows complicated. One write type limits capability so we can validate it well. Three questions need owners: whether tools deduplicate keys, which regions may process each data class, and what content retention is allowed.

**Bridge:** The rollout should answer those questions while controlling risk.

## 12 — Prove the risky part before widening (1 min 30 sec)

**Say:** First deliver a read-only sandbox. Then fault-inject timeouts and crashes around the write path. Only after duplicate-write and permission checks pass should a real team pilot begin. A second team should be able to onboard from the docs without gateway code changes. Expand based on evidence from those gates.

**Close:** Start narrow, learn from real use, and expand only when the evidence supports it.
