# 10. Slide outline

> **11 slides, about 16–17 minutes.** That leaves a few minutes for questions before the 20-minute limit.
> Each slide has **one key line**. If you remember only that line, the slide still works.

**The deck I present:** [Agent-Execution-Gateway-reviewed.pptx](Agent-Execution-Gateway-reviewed.pptx), built by [archive/build_deck.py](archive/build_deck.py).
**The backup** (a 1:1 copy): [deck_example/Agent-Execution-Gateway-example.pptx](deck_example/Agent-Execution-Gateway-example.pptx).
**What to say on each slide:** [11-presenting-with-triage.md](11-presenting-with-triage.md).

---

## ⏱️ Time plan

```mermaid
flowchart LR
    A["Framing<br/>slides 1–3<br/>3.5 min"] --> B["Design<br/>slides 4–7<br/>6.5 min"]
    B --> C["Deep dives<br/>slides 8–9<br/>4 min"]
    C --> D["Wrap-up<br/>slides 10–11<br/>2.5 min"]
```

---

## 🎞️ The slides

| # | Slide | On the slide | 🗣️ Key line | Min |
| --- | --- | --- | --- | --- |
| 1 | **Enterprise Agent Execution Gateway** | Title, the two deep dives, a small stack diagram (agents → gateway components → models + tools) | *"A small, safe v1, with deep dives on human approval and cost controls."* | 0.5 |
| 2 | **The problem** | Today: three agents, three different stacks (red = risky). With the gateway: they bring only prompt + tools | *"Every team rebuilds the same risky parts. Solve them once."* | 1.5 |
| 3 | **Assumptions, requirements and risks** | 5 assumptions, top 3 risks with defences, the "Must do" strip | *"Five assumptions keep v1 small. The design is built around three risks."* | 1.5 |
| 4 | **Architecture** | Network diagram with the red trust-boundary numbers | *"The gateway runs the loop and makes every call. Teams never hold user tokens."* | 1.5 |
| 5 | **What I built: a small working gateway** | The demo diagram; real · stand-ins · not built yet · try it | *"Same design, running on my laptop."* | 1.5 |
| 6 | **Who owns what, and where we check** | The request path coloured by owner; the 4 checks; the ownership strip | *"Model output is never trusted. It's checked before every tool call."* | 1.5 |
| 7 | **One run, end to end** | Timeline of 6 steps; the branch when the write times out | *"Save each step before acting. If the write times out: unknown, not failed."* | 2 |
| 8 | **Deep dive 1: Human approval** | The demo's approval prompt; y / n / l; the 4 API checks (403 / 409); the approvals row; self-test proof | *"The employee approves the exact action, once, for a limited time."* | 2 |
| 9 | **Deep dive 2: Cost controls** | 3 levels (per call, per run, per team); the per-run check | *"The team declares a limit. The gateway enforces it."* | 2 |
| 10 | **Trade-offs, open questions and the plan** | 3 alternatives, 3 open questions, 4 phases with "done when"; closing line | *"Start narrow, prove it is safe, then widen."* | 1.5 |
| 11 | **Behind the scenes** | The repo as a file tree, how I worked in 4 steps, the repo link | *"Build the agent, feel the problems, design the fix, prove it in code."* | 1 |

**Total: about 16.5 minutes.**

---

## ✅ The brief, item by item

| # | The brief asks for | Slide |
| --- | --- | --- |
| 1 | Assumptions | 3 |
| 2 | The most important requirements | 3 ("Must do") |
| 3 | An architecture diagram with trust boundaries | 4, 6 |
| 4 | One end-to-end run, including a write that times out when it may already have happened | 7 |
| 5 | Two deep dives | 8, 9 |
| 6 | Alternatives, trade-offs and open questions | 10 |
| 7 | A delivery and validation plan | 10 |

---

## 🎤 Opening and closing

**Opening (slide 1):**
> "Before designing, I made a few assumptions. Please correct me if any are wrong, because they change the design. I'll also show a small version I built, to check the design holds up."

**Closing (slide 10):**
> "The pilot will show where I'm wrong. The first things I'd watch are duplicate writes, which must stay at zero, approval rejections, and cost per team. I'd rather start narrow and safe, and earn the right to widen."

---

## 🧭 Why these two deep dives

| Deep dive | Why it's worth the time |
| --- | --- |
| **Human approval** | Where safety meets the user: pausing for hours, approving the exact action, never writing twice. It ties straight to the run on slide 7, and the demo shows it working. |
| **Cost controls** | What makes a shared platform affordable to run: every call costs money, and the gateway is the only place that sees all of it. Per call and per run are built in the demo. |

---

## 💡 Presenting tips

- **Slide 4 is your anchor.** Point back to it: *"This is the tool runner from the architecture."* Its labels are small, so point at areas rather than reading box names.
- **Slide 7 is the one the brief requires.** Rehearse it aloud: first the timeline (30 s), then the timeout branch (30 s).
- **Keep slides light.** The detail is in the speaker notes and in these md files.
- **If you don't know:** *"I'd check that with the tool owners before committing."* That's a good answer.
- **Rehearse with a timer** at least three times. Most people run long on the architecture and rush the deep dives, which score the most.
- **The demo is optional:** `python -m gateway.selftest` shows approval, timeouts, crash recovery and the cost limit in a few seconds, with no API key.
- **Don't quote euro amounts from the demo.** Its prices are placeholders. "Under a cent per run" is your own measurement and is safe.
