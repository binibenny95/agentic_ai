# 02 — Components of an agent

An agent has five parts.

## 1. Model
The AI model (for example GPT or Claude). It reads the situation and **decides** what to do next.
It does not do anything itself; it only suggests.

## 2. Instructions
A fixed text given to the model at the start (often called the *system prompt*).
It tells the model its role, its goal and its rules.

> "You are a CI triage assistant. Find why the build failed and suggest a fix."

## 3. Tools
Functions the agent can use to work with real systems, for example:
- `get_run_logs`: read build logs
- `read_file`: read a file from the repo
- `create_issue`: create a GitHub issue

The model is told each tool's name, what it does and what inputs it needs.
When the model wants to use one, it replies with a request such as *"call `get_run_logs` with run_id 123"*.
**Our code** runs the tool, not the model.

## 4. Loop
The code that connects everything:

```
1. Send the instructions, the goal and the history to the model
2. Model replies with a tool request, or with a final answer
3. If it's a tool request: run the tool, add the result to the history, go back to 1
4. If it's a final answer: stop
```

## 5. Memory
The history of the conversation so far: the goal, the tool requests and the tool results.
The model sees this history on every turn; that is how it "remembers" what it has already done.

## How they fit together

```
            Instructions + Goal
                    │
                    ▼
   ┌────────►    Model    ─── final answer ──► Done
   │                │
   │          tool request
   │                ▼
   │          Our code runs the tool
   │                │
   └── result ◄─────┘    (everything is saved in Memory)
```

## Takeaway

**Model** decides, **tools** act, **our code** runs the **loop**, and **memory** keeps track of what has happened.
