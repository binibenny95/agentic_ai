"""A tiny, runnable Agent Execution Gateway.

It runs the CI triage agent the way the design describes:
the gateway runs the loop, makes every model and tool call, pauses for approval,
and never repeats a write. See gateway/README.md.
"""
