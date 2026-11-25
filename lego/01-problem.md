# 1. The problem

## Today

Many teams in the company are building AI agents. Each team builds the same parts itself:

- connecting to models
- connecting to tools
- login and permissions
- retries
- monitoring

This causes:

- **Duplication:** the same work is done many times.
- **Inconsistent controls:** each team follows different security rules.
- **Operational risk:** no one sees the full picture of what agents are doing.

## What the company wants

**One shared Agent Execution Gateway.** Teams run their agents through it, and it handles the common, risky parts in one place.

## The example agent

An engineering-support agent that:

1. Gets a goal from a logged-in employee.
2. Picks an approved model.
3. Searches docs, but only the docs that employee can see.
4. Reads from the issue tracker.
5. Prepares a proposed issue or code change.
6. Asks the employee before writing anything.
7. Continues after approval.
8. Records what it did and why.

## Rules the design must follow

| Area | In plain words |
| --- | --- |
| Models | Use more than one provider. Teams don't deal with each provider's API. Use only models that are active and approved in the registry. |
| Tools and identity | The agent never does more than the employee can. Keep "acting as the user" separate from "acting as the system". |
| Approval | Pause for minutes or hours. On resume, use the same agent, policy and tool versions. |
| Reliability | Calls can fail, time out or return bad output. A message may arrive twice, but a write must never happen twice. Plan for half-finished work. |
| Governance | Record who started it, which model and tools were used, which rules applied, whether it was approved, and the cost and quality. Logs must not become a copy of secrets. |

## What to present

1. Assumptions
2. The most important requirements
3. An architecture diagram with trust boundaries
4. One end-to-end run, including a write that times out when it may already have happened
5. Two deep dives, chosen from the list of 9
6. Alternatives, trade-offs and open questions
7. A delivery and validation plan

## The key hint

"Your reasoning matters more than the number of components." Keep the design small and clear.

## In one sentence

Give every team one safe, shared way to run agents, so that security, approvals, reliability and monitoring are solved once instead of by every team.
