"""Prompts for Pokemon agent."""
from pokemon_agent.prompts.assistant import ASSISTANT_SYSTEM_PROMPT
from pokemon_agent.prompts.guardrails import GUARDRAILS_SYSTEM_PROMPT
from pokemon_agent.prompts.router import ROUTER_SYSTEM_PROMPT

__all__ = [
    "ASSISTANT_SYSTEM_PROMPT",
    "GUARDRAILS_SYSTEM_PROMPT",
    "ROUTER_SYSTEM_PROMPT",
]
