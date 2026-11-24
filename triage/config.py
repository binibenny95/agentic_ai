"""Model settings.

Default is the cheapest Claude model, for testing. Override with the
CLAUDE_MODEL environment variable or --model (e.g. claude-sonnet-5-5).
The API key is read from ANTHROPIC_API_KEY by the Anthropic SDK.
"""
import os

DEFAULT_MODEL = "claude-haiku-5-5"


def get_model(override: str | None = None) -> str:
    return override or os.getenv("CLAUDE_MODEL", DEFAULT_MODEL)
