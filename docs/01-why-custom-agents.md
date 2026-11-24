# 01 — Why build custom agents?

Tools like Claude Code and ChatGPT can already act as agents. So why do companies build their own?

## The short answer

Claude Code and ChatGPT are built for **one person, sitting at their computer, asking for help**.

Companies often need an agent that works **inside their own product or process**, for many users, with their rules.

## Main reasons

**1. It runs on its own**
It starts when something happens (a build fails, a ticket arrives), not when a person types a request.

**2. Different users**
The users may not be developers. They use the agent from a web page or a chat tool such as Slack, not a terminal.

**3. It does one job**
It has only the few tools it needs, so it is safer, more predictable and easier to test.

**4. It acts as the right person**
It must respect each user's permissions and never see their passwords or tokens.

**5. Company rules**
Only approved AI models, a record of who did what, and approval before risky actions.

**6. Cost control**
Choose a cheaper model where it is good enough, limit the number of steps and track the cost per team.

## Example

| | Using Claude Code | Custom agent |
|---|---|---|
| Who starts it | I ask it myself | it starts automatically when a build fails |
| Permissions | mine | limited to what this job needs |
| What it can do | almost anything | only read logs and code, then suggest a fix |

## Takeaway

Claude Code and ChatGPT are great for personal work.
Custom agents are for repeatable jobs inside a company, where control matters.
