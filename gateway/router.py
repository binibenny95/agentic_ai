"""Model router: only approved, active models; one interface for every provider.

v1 has one provider adapter (Anthropic). A second provider is one more class
with the same `call` method.
"""
import anthropic

from . import registry


class AnthropicAdapter:
    def __init__(self):
        self.client = anthropic.Anthropic()  # the GATEWAY's key, never the employee's token

    def call(self, model: str, system: str, messages: list, tools: list):
        return self.client.messages.create(
            model=model, max_tokens=16000, system=system, tools=tools,
            output_config={"effort": "low"}, messages=messages,
        )


ADAPTERS = {"anthropic": AnthropicAdapter}
_instances: dict = {}


def pick_model(agent: registry.Agent) -> dict:
    candidates = registry.approved_models(agent.needs)
    if not candidates:
        raise RuntimeError(f"No approved model supports {agent.needs}")
    return candidates[0]  # simple rule: first = cheapest. Easy to explain and audit.


def call(model: dict, system: str, messages: list, tools: list):
    provider = model["provider"]
    if provider not in _instances:
        _instances[provider] = ADAPTERS[provider]()
    return _instances[provider].call(model["id"], system, messages, tools)
