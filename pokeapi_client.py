"""PokeAPI client for querying Pokemon data."""
import logging
from typing import Any

import httpx

logger = logging.getLogger(__name__)

BASE_URL = "https://pokeapi.co/api/v2"


class PokeAPIClient:
    """Client for interacting with the PokeAPI."""
    
    def __init__(self):
        self.base_url = BASE_URL
        self.client = httpx.AsyncClient(timeout=10.0)
    
    async def get_pokemon(self, name_or_id: str | int) -> dict[str, Any]:
        """Get Pokemon details by name or ID."""
        url = f"{self.base_url}/pokemon/{str(name_or_id).lower()}"
        response = await self.client.get(url)
        response.raise_for_status()
        return response.json()
    
    async def list_pokemon(self, limit: int = 20, offset: int = 0) -> dict[str, Any]:
        """List Pokemon with pagination."""
        url = f"{self.base_url}/pokemon"
        response = await self.client.get(url, params={"limit": limit, "offset": offset})
        response.raise_for_status()
        return response.json()
    
    async def get_pokemon_species(self, name_or_id: str | int) -> dict[str, Any]:
        """Get Pokemon species details."""
        url = f"{self.base_url}/pokemon-species/{str(name_or_id).lower()}"
        response = await self.client.get(url)
        response.raise_for_status()
        return response.json()
    
    async def get_type(self, name_or_id: str | int) -> dict[str, Any]:
        """Get type details and Pokemon of that type."""
        url = f"{self.base_url}/type/{str(name_or_id).lower()}"
        response = await self.client.get(url)
        response.raise_for_status()
        return response.json()
    
    async def get_ability(self, name_or_id: str | int) -> dict[str, Any]:
        """Get ability details."""
        url = f"{self.base_url}/ability/{str(name_or_id).lower()}"
        response = await self.client.get(url)
        response.raise_for_status()
        return response.json()
    
    async def get_evolution_chain(self, chain_id: int) -> dict[str, Any]:
        """Get evolution chain details."""
        url = f"{self.base_url}/evolution-chain/{chain_id}"
        response = await self.client.get(url)
        response.raise_for_status()
        return response.json()
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()


# Global client instance
_pokeapi_client: PokeAPIClient | None = None


def get_pokeapi_client() -> PokeAPIClient:
    """Get or create the global PokeAPI client."""
    global _pokeapi_client
    if _pokeapi_client is None:
        _pokeapi_client = PokeAPIClient()
    return _pokeapi_client
