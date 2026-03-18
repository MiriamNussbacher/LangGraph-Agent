"""Router for intent classification."""
import logging
from typing import Any

from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

from pokemon_agent.prompts import ROUTER_SYSTEM_PROMPT

logger = logging.getLogger(__name__)


class IntentClassification(BaseModel):
    """Intent classification result."""
    
    intent: str = Field(description="The classified intent category")
    confidence: float = Field(description="Confidence score between 0 and 1")
    reasoning: str = Field(description="Brief explanation of the classification")


def create_router_node(model: str = "gpt-4o-mini"):
    """Create intent router node."""
    
    async def router_node(state: dict[str, Any]) -> dict[str, Any]:
        """Route based on intent classification."""
        messages = state.get("messages", [])
        
        if not messages:
            return {
                "intent": "general_chat",
                "confidence": 0.5,
            }
        
        # Get the last user message
        user_message = None
        for msg in reversed(messages):
            if hasattr(msg, "type") and msg.type == "human":
                user_message = msg.content
                break
        
        if not user_message:
            return {
                "intent": "general_chat",
                "confidence": 0.5,
            }
        
        # Create LLM for classification
        llm = ChatGoogleGenerativeAI(model=model, temperature=0.0)
        structured_llm = llm.with_structured_output(IntentClassification)
        
        prompt = f"{ROUTER_SYSTEM_PROMPT}\n\nUser message: {user_message}\n\nClassify this message."
        
        try:
            classification = await structured_llm.ainvoke(prompt)
            logger.info(
                f"Intent classified: {classification.intent} (confidence: {classification.confidence})"
            )
            return {
                "intent": classification.intent,
                "confidence": classification.confidence,
            }
        except Exception as e:
            logger.error(f"Router classification failed: {e}")
        
        # Default to low confidence if classification fails
        return {
            "intent": "general_pokemon",
            "confidence": 0.3,
        }
    
    return router_node


def route_by_confidence(state: dict[str, Any]) -> str:
    """Route based on confidence score.
    
    Args:
        state: Current agent state
        
    Returns:
        Next node name: "guardrails" or "pokemon_assistant"
    """
    intent = state.get("intent", "")
    confidence = state.get("confidence", 0.0)
    
    # Route to guardrails if:
    # 1. Intent is explicitly out of scope
    # 2. Confidence is too low
    out_of_scope_intents = {
        "game_strategy",
        "trading",
        "breeding",
        "locations",
        "storyline",
        "merchandise",
        "general_chat",
        "other",
    }
    
    if intent in out_of_scope_intents or confidence < 0.5:
        logger.info(f"Routing to guardrails: intent={intent}, confidence={confidence}")
        return "guardrails"
    
    logger.info(f"Routing to assistant: intent={intent}, confidence={confidence}")
    return "pokemon_assistant"
