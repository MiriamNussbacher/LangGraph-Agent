"""Pokemon agent graph implementation."""
import logging
from typing import Any

from langchain_core.messages import SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.constants import END
from langgraph.graph import StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from pokemon_agent.guardrails import create_guardrails_node
from pokemon_agent.prompts import ASSISTANT_SYSTEM_PROMPT
from pokemon_agent.router import create_router_node, route_by_confidence
from pokemon_agent.state import PokemonAgentState
from pokemon_agent.tools import POKEMON_TOOLS

logger = logging.getLogger(__name__)

# Circuit breaker threshold
MAX_CONSECUTIVE_FAILURES = 3


def _create_assistant_node(model: str = "gpt-4o-mini"):
    """Create the main Pokemon assistant node."""
    llm = ChatGoogleGenerativeAI(model=model, temperature=0.3).bind_tools(POKEMON_TOOLS)
    
    async def assistant_node(state: dict[str, Any]) -> dict[str, Any]:
        messages = state.get("messages", [])
        response = await llm.ainvoke(
            [SystemMessage(content=ASSISTANT_SYSTEM_PROMPT)] + messages
        )
        return {"messages": [response]}
    
    return assistant_node


def _tools_or_end_with_circuit_breaker(state: dict) -> str:
    """Route with circuit breaker check."""
    consecutive_failures = state.get("consecutive_failures", 0)
    if consecutive_failures >= MAX_CONSECUTIVE_FAILURES:
        logger.warning(
            f"Circuit breaker triggered after {consecutive_failures} consecutive failures"
        )
        return END
    return tools_condition(state)


def create_graph() -> StateGraph:
    """Create the Pokemon agent's state graph."""
    
    graph = StateGraph(PokemonAgentState)
    
    # Create nodes
    router = create_router_node(model="gemini-2.0-flash-lite")
    guardrails = create_guardrails_node(model="gemini-2.0-flash-lite")
    assistant = _create_assistant_node(model="gemini-2.0-flash-lite")
    tool_node = ToolNode(POKEMON_TOOLS)
    
    # Add nodes to graph
    graph.add_node("router", router)
    graph.add_node("guardrails", guardrails)
    graph.add_node("pokemon_assistant", assistant)
    graph.add_node("tools", tool_node)
    
    # START -> router
    graph.set_entry_point("router")
    
    # Router decides: guardrails or main assistant
    graph.add_conditional_edges(
        "router",
        route_by_confidence,
        {
            "guardrails": "guardrails",
            "pokemon_assistant": "pokemon_assistant",
        },
    )
    
    # Guardrails is terminal
    graph.add_edge("guardrails", END)
    
    # Main assistant can use tools or finish
    graph.add_conditional_edges(
        "pokemon_assistant",
        _tools_or_end_with_circuit_breaker,
        {"tools": "tools", END: END},
    )
    
    # Tools return to assistant
    graph.add_edge("tools", "pokemon_assistant")
    
    return graph
