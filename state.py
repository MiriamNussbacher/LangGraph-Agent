"""State management for Pokemon agent."""
import logging
from typing import Annotated, Any

from langchain_core.messages import AnyMessage, HumanMessage
from langgraph.graph import MessagesState, add_messages

logger = logging.getLogger(__name__)


def keep_existing_or_new(existing: str | None, new: str | None) -> str | None:
    """Reducer that keeps existing value unless new is provided."""
    return new if new is not None else existing


def keep_existing_or_new_float(existing: float | None, new: float | None) -> float | None:
    """Reducer that keeps existing float value unless new is provided."""
    return new if new is not None else existing


def increment_counter(existing: int, new: int) -> int:
    """Reducer that increments counter (used for circuit breaker)."""
    return existing + new


class PokemonAgentState(MessagesState):
    """State for Pokemon agent."""
    
    # Core conversation state
    user_message: HumanMessage | None = None
    chat_messages: Annotated[list[AnyMessage], add_messages]
    current_date: str | None = None
    user_id: Any | None = None
    
    # Intent routing
    intent: Annotated[str | None, keep_existing_or_new] = None
    confidence: Annotated[float | None, keep_existing_or_new_float] = None
    
    # Circuit breaker for tool failures
    consecutive_failures: Annotated[int, increment_counter] = 0
    
    # Context for responses
    last_query_type: Annotated[str | None, keep_existing_or_new] = None
