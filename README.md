# Pokemon Agent

A conversational Pokemon assistant built with LangGraph, using the PokeAPI for data and Google Generative AI for responses.

## Features

- Query Pokemon details, stats, abilities, and types
- Interactive conversation with guardrails and routing
- Circuit breaker for error handling

## Setup

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Set up your Google AI API key (for ChatGoogleGenerativeAI)

## Usage

Run the agent by importing and using the graph:

```python
from pokemon_agent.graph import create_graph

graph = create_graph()
# Use the graph for conversations
```

## Project Structure

- `graph.py`: Main graph implementation
- `state.py`: State management
- `router.py`: Routing logic
- `guardrails.py`: Safety checks
- `pokeapi_client.py`: API client for PokeAPI
- `prompts/`: System prompts
- `tools/`: Query tools