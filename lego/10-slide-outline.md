# 10. Slide outline

> **14 slides, about 18 minutes.** That leaves a 2-minute buffer before the 20-minute limit.
> Each slide has **one key line**. If you remember only that line, the slide still works.

---

## ⏱️ Time plan

```mermaid
flowchart LR
    A["Framing<br/>slides 1–4<br/>4 min"] --> B["Design<br/>slides 5–8<br/>7 min"]
    B --> C["Deep dives<br/>slides 9–12<br/>5 min"]
    C --> D["Wrap-up<br/>slides 13–14<br/>2 min"]
```

---

## 🎞️ The slides

| # | Slide | On the slide | 🗣️ Key line | Min | From |
| --- | --- | --- | --- | --- | --- |
| 1 | **Title + my approach** | Title, your name, one line on the approach | *"A small, safe v1, with deep dives on human approval and onboarding."* | 0.5 | — |
| 2 | **The problem** | Today vs gateway diagrams | *"Every team rebuilds the same risky parts. Solve them once."* | 1 | 01 |
| 3 | **Assumptions** | The 5 assumptions table | *"Please correct me if any of these is wrong; they change the design."* | 1 | 02 |
| 4 | **Requirements + risks** | F1–F7 (short), top 3 risks, out of scope | *"I designed around three risks: permission leak, duplicate write, secrets in logs."* | 1.5 | 03 |
| 5 | **Architecture** | Network view diagram | *"The gateway runs the loop and makes every call. Teams never hold user tokens."* | 2 | 04 |
| 6 | **Gateway vs team + trust boundaries** | Split table, 4 boundaries, 2 identities | *"Model output is never trusted. It's checked before every tool call."* | 1.5 | 04 |
| 7 | **Runtime: the happy path** | Sequence diagram + "what is saved" | *"Save each step before acting. While waiting for approval, the run lives only in the database."* | 2 | 05 |
| 8 | **Runtime: write times out** | Timeout flowchart | *"Unknown, not failed. Check first, retry with the same key, or ask a person."* | 1.5 | 05 |
| 9 | **Deep dive 1: approval** | Approval card mock-up + checks flowchart | *"The employee approves the exact action, once, for a limited time."* | 1.5 | 06 |
| 10 | **Deep dive 1: failures + trade-offs** | 4–5 failure cases, 2–3 trade-offs | *"Every write needs approval in v1. The pilot data tells us where to relax it."* | 1 | 06 |
| 11 | **Deep dive 2: onboarding** | 5-step flow + agent definition YAML | *"The safe way must be the easy way. First run within one day."* | 1.5 | 07 |
| 12 | **Deep dive 2: DX + failures + trade-offs** | Top DX features, bypass risk, trade-offs | *"The real risk is teams going around the gateway, so I'd measure it."* | 1 | 07 |
| 13 | **Trade-offs + open questions** | 3–4 key decisions, 3 open questions | *"Here is what I gave up, and what I still need to find out."* | 1 | 08 |
| 14 | **Delivery plan + close** | 4 phases with "done when" | *"Start narrow, prove it is safe, then widen."* | 1 | 09 |

**Total: 18 minutes**

---

## 🎤 Opening and closing

**Opening (slide 1):**
> "Before designing, I made a few assumptions. Please correct me if any are wrong, because they change the design."

**Closing (slide 14):**
> "The pilot will show where I'm wrong. The first things I'd watch are duplicate writes, which must stay at zero, and approval rejections. I'd rather start narrow and safe, and earn the right to widen."

---

## 💡 Presenting tips

- **The architecture slide is your anchor.** Point back to it: *"This is the tool runner from slide 5."*
- **Keep slides light.** Detail lives in your head and in the md files, not on the slide.
- **If you don't know:** *"I'd check that with the tool owners before committing."* That's a good answer.
- **Rehearse with a timer** at least three times. Most people run long on the architecture and rush the deep dives, which score the most.
