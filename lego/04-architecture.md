# 4. Architecture

> **The core decision:** the gateway **runs the agent loop** and makes **every** model and tool call.
> Teams describe their agent; they never hold user tokens and never call tools directly.

---

## 🗺️ The big picture

```mermaid
flowchart TB
    EMP(["👤 Employee"])

    subgraph TEAM["🧠 Product team"]
        UI["Team app<br/>chat + approve button"]
        DEF["Agent definition<br/>prompt · tools · limits"]
    end

    subgraph GW["🛡️ Agent Execution Gateway"]
        API["🚪 API<br/>checks login, starts runs,<br/>receives approvals"]
        RUN["🔁 Run engine<br/>runs the loop step by step,<br/>pauses and resumes"]
        MR["🤖 Model router<br/>picks an approved model,<br/>one API for all providers"]
        TR["🧰 Tool runner<br/>checks rules, calls tools as the user,<br/>stops duplicate writes"]
        LOG["📊 Audit and cost log"]
        DB[("💾 Run store<br/>runs · steps · approvals")]
        REG[("📚 Registry<br/>agents · tools")]
    end

    subgraph EXT["🌐 Outside systems"]
        SSO["🔑 Company login (SSO)"]
        MREG["📋 AI Model Registry"]
        PROV["☁️ Model providers"]
        TOOLS["🗂️ Docs · Issue tracker · Source control"]
    end

    EMP --> UI
    UI --> API
    DEF -. registered once .-> REG
    API --> RUN
    RUN <--> DB
    RUN --> MR
    RUN --> TR
    RUN --> LOG
    MR --> MREG
    MR --> PROV
    TR --> TOOLS
    API -. verify token .-> SSO
    TR -. user's token .-> SSO
```

---

## 🌐 Network view

Where each part runs, and where data crosses a boundary. The red numbers are the trust boundaries explained below.

![Network view of the gateway](04-architecture-network.svg)

---

## 🧩 The components (5 + 2 stores)

| Component | Its one job |
| --- | --- |
| 🚪 **API** | The front door. Checks the employee's login, starts a run, accepts approve or reject. |
| 🔁 **Run engine** | Runs the agent loop: ask the model, call a tool, repeat. **Saves every step** so a run can pause and resume. |
| 🤖 **Model router** | Picks a model that is approved and active in the Model Registry. Hides the differences between providers. |
| 🧰 **Tool runner** | Before each tool call: is this tool allowed? Is it a write (then approval is needed)? Calls the tool **with the employee's token**. Makes sure a write never runs twice. |
| 📊 **Audit and cost log** | Records who, which model, which tools, which rules, approval, cost. **Metadata only.** |
| 💾 **Run store** | A database with each run's status, steps and approvals. |
| 📚 **Registry** | Which agents exist, which tools they may use, and whether each tool reads or writes. |

---

## 🤝 Gateway vs product team

| 🛡️ The gateway owns | 🧠 The product team owns |
| --- | --- |
| Login check and calling tools as the user | The agent's prompt and instructions |
| Model choice and talking to providers | Which tools the agent needs |
| Approval before writes | The app where people chat and approve |
| Saving state, pause and resume | Answer quality and their own tests |
| Logs, audit, cost | Deciding when the agent is good enough to ship |

**Why the gateway runs the loop:** all the state is in one place, so pausing for hours and resuming is just "load the saved steps and continue". If team code ran the loop, every team would have to solve pause and resume again. That's the problem we're trying to remove.

**The trade-off:** teams get less freedom than with fully custom code. That's fine for v1. If teams need custom logic later, we can add it after the pilot.

---

## 🧱 Trust boundaries: where we check, and why

```mermaid
flowchart LR
    E(["👤 Employee"]) -- "① Is this really them?" --> G["🛡️ Gateway"]
    G -- "② Is the model's request allowed?" --> G
    G -- "③ Only allowed data leaves" --> P["☁️ Model providers"]
    G -- "④ Act as the user" --> T["🗂️ Enterprise tools"]
```

| # | Boundary | The check |
| --- | --- | --- |
| ① | Employee → gateway | Verify the login token with the company SSO. |
| ② | Model output → tool call | **Model output is not trusted.** A document could contain "ignore your instructions..." (prompt injection). Check every request against the tool list, the tool's input format and the approval rule. |
| ③ | Gateway → model providers | Data leaves the company. Only use models the registry allows for this kind of data and region. |
| ④ | Gateway → enterprise tools | Use the **employee's token**, so the tool itself enforces their permissions. |

---

## 🔑 Two identities

| Identity | Used for |
| --- | --- |
| 👤 **The employee's (delegated)** | Every tool call that reads or writes user data: docs, issues, code. |
| 🤖 **The gateway's own (workload)** | System work only: calling model providers, writing logs, background checks. **Never** to read or write user data. |
