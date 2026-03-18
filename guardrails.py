"""Guardrails node for out-of-scope requests."""
import logging
from typing import Any

from langchain_core.messages import AIMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from pokemon_agent.prompts import GUARDRAILS_SYSTEM_PROMPT

logger = logging.getLogger(__name__)


def create_guardrails_node(model: str = "gpt-4o-mini"):
    """Create guardrails node for out-of-scope requests."""
    
    async def guardrails_node(state: dict[str, Any]) -> dict[str, Any]:
        messages = state.get("messages", [])
        llm = ChatGoogleGenerativeAI(model=model, temperature=0.7)
        response = await llm.ainvoke(
            [SystemMessage(content=GUARDRAILS_SYSTEM_PROMPT)] + messages
        )
        return {"messages": [response]}
    
    return guardrails_node
