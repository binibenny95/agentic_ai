# 2. Assumptions

> The case file leaves some things open on purpose. These assumptions fill the gaps and **keep v1 small**.
> If one turns out to be wrong, say: *"I assumed X. If it's Y, I'd change Z."*

---

## 📋 The five assumptions

| # | Assumption | Why it keeps things simple |
| --- | --- | --- |
| 1 | 🔑 **Login already exists.** The company has single sign-on, and the gateway receives the employee's login token. | We don't design login. |
| 2 | 🛂 **Tools check permissions themselves.** The docs, issue tracker and source-control systems have APIs that accept the user's token and only return what that user may see. | The gateway passes the user's identity on. It doesn't copy everyone's permissions. |
| 3 | 🌱 **Small start.** One pilot team, a few thousand runs a day. Safety matters more than speed. | No need to design for huge scale. |
| 4 | ✍️ **Every write needs approval (gateway rule, all agents).** For the pilot, the only write tool is *create issue*; code changes and other write tools come later. | One safety rule for everyone, and only one write path to make safe in v1. |
| 5 | 🧠 **Teams own the "brain", the gateway owns the "hands".** Teams own the prompt, instructions and which tools the agent needs. The gateway runs the loop and makes every model and tool call. | A clear split: it answers "gateway vs team" in one line. |

---

## 🧠 vs ✋ Assumption 5 as a picture

```mermaid
flowchart TB
    subgraph TEAM["🧠 Product team owns: the brain"]
        P["Agent definition<br/>prompt · instructions · tools needed"]
    end
    subgraph GW["✋ Gateway owns: the hands"]
        R["Runs the loop"]
        M["Calls models"]
        T["Calls tools"]
        AP["Asks for approval"]
        L["Records everything"]
    end
    P -- "registered once" --> GW
    GW --> EXT[(Models +<br/>enterprise tools)]
```

Teams **never** call a model or tool directly. That's what lets the gateway enforce the rules for every team.

---

## 🔄 If an assumption is wrong

| If this turns out false... | ...I would change |
| --- | --- |
| Tools can't take a user token (#2) | The gateway would need its own permission check before each call. That's more work, so it moves to later. |
| Load is much higher (#3) | Add a queue and more workers. The design stays the same. |
| Teams need code changes in v1 (#4) | Add it as a second write tool, with the same approval and safe-write rules as *create issue*. |
