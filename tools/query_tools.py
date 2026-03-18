"""Query tools for PokeAPI."""
import logging
from typing import Annotated

from langchain_core.tools import ToolException, tool
from langgraph.prebuilt import InjectedState

from pokemon_agent.pokeapi_client import get_pokeapi_client

logger = logging.getLogger(__name__)


@tool
async def get_pokemon_details(
    state: Annotated[dict, InjectedState],
    pokemon_name: str,
) -> str:
    """
    Get detailed information about a specific Pokemon by name or ID.
    Use this when the user asks about a Pokemon's stats, abilities, types, or general information.
    
    Args:
        state: Current conversation state (injected)
        pokemon_name: The Pokemon name (e.g., 'pikachu', 'charizard') or ID number
        
    Returns:
        Detailed Pokemon information including stats, abilities, and types
    """
    try:
        client = get_pokeapi_client()
        data = await client.get_pokemon(pokemon_name)
        
        # Format response
        result = f"**{data['name'].capitalize()}** (#{data['id']})\n\n"
        
        # Types
        types = [t['type']['name'] for t in data['types']]
        result += f"**Types:** {', '.join(types).capitalize()}\n\n"
        
        # Stats
        result += "**Base Stats:**\n"
        for stat in data['stats']:
            stat_name = stat['stat']['name'].replace('-', ' ').title()
            result += f"• {stat_name}: {stat['base_stat']}\n"
        
        # Abilities
        abilities = [a['ability']['name'].replace('-', ' ').title() for a in data['abilities']]
        result += f"\n**Abilities:** {', '.join(abilities)}\n"
        
        # Height and Weight
        height_m = data['height'] / 10  # decimeters to meters
        weight_kg = data['weight'] / 10  # hectograms to kg
        result += f"\n**Physical:** Height: {height_m}m, Weight: {weight_kg}kg\n"
        
        return result
    
    except Exception as e:
        logger.error(f"Failed to get Pokemon details for {pokemon_name}", exc_info=e)
        raise ToolException(f"Could not find Pokemon '{pokemon_name}'. Please check the name and try again.") from e


@tool
async def list_pokemon(
    state: Annotated[dict, InjectedState],
    limit: int = 20,
) -> str:
    """
    List available Pokemon. Use this when the user wants to see a list of Pokemon
    or browse available Pokemon.
    
    Args:
        state: Current conversation state (injected)
        limit: Maximum number of Pokemon to return (default 20, max 50)
        
    Returns:
        A list of Pokemon names
    """
    try:
        client = get_pokeapi_client()
        limit = min(limit, 50)  # Cap at 50
        data = await client.list_pokemon(limit=limit)
        
        result = f"**Available Pokemon** (showing {limit} of {data['count']}):\n\n"
        
        for i, pokemon in enumerate(data['results'], 1):
            result += f"{i}. {pokemon['name'].capitalize()}\n"
        
        return result
    
    except Exception as e:
        logger.error("Failed to list Pokemon", exc_info=e)
        raise ToolException("Failed to retrieve Pokemon list.") from e


@tool
async def get_pokemon_by_type(
    state: Annotated[dict, InjectedState],
    type_name: str,
) -> str:
    """
    Find Pokemon of a specific type. Use this when the user asks for Pokemon
    of a particular type (e.g., fire, water, electric).
    
    Args:
        state: Current conversation state (injected)
        type_name: Pokemon type (e.g., 'fire', 'water', 'electric', 'grass')
        
    Returns:
        List of Pokemon of the specified type
    """
    try:
        client = get_pokeapi_client()
        data = await client.get_type(type_name)
        
        result = f"**{type_name.capitalize()} Type Pokemon:**\n\n"
        
        # Damage relations
        result += "**Strengths:**\n"
        double_damage_to = [t['name'] for t in data['damage_relations']['double_damage_to']]
        if double_damage_to:
            result += f"Super effective against: {', '.join(double_damage_to).capitalize()}\n"
        
        result += "\n**Weaknesses:**\n"
        double_damage_from = [t['name'] for t in data['damage_relations']['double_damage_from']]
        if double_damage_from:
            result += f"Weak to: {', '.join(double_damage_from).capitalize()}\n"
        
        # List some Pokemon of this type (limit to 15)
        result += f"\n**Some {type_name.capitalize()} Pokemon:**\n"
        pokemon_list = data['pokemon'][:15]
        for p in pokemon_list:
            result += f"• {p['pokemon']['name'].capitalize()}\n"
        
        if len(data['pokemon']) > 15:
            result += f"\n...and {len(data['pokemon']) - 15} more!"
        
        return result
    
    except Exception as e:
        logger.error(f"Failed to get Pokemon by type {type_name}", exc_info=e)
        raise ToolException(f"Could not find type '{type_name}'. Try types like fire, water, grass, electric.") from e


@tool
async def get_pokemon_ability(
    state: Annotated[dict, InjectedState],
    ability_name: str,
) -> str:
    """
    Get information about a Pokemon ability. Use this when the user asks
    about what an ability does or which Pokemon have a specific ability.
    
    Args:
        state: Current conversation state (injected)
        ability_name: Ability name (e.g., 'overgrow', 'blaze', 'lightning-rod')
        
    Returns:
        Ability description and Pokemon that can have it
    """
    try:
        client = get_pokeapi_client()
        data = await client.get_ability(ability_name)
        
        result = f"**{data['name'].replace('-', ' ').title()}**\n\n"
        
        # Get English effect
        for effect in data['effect_entries']:
            if effect['language']['name'] == 'en':
                result += f"**Effect:** {effect['short_effect']}\n\n"
                break
        
        # List some Pokemon with this ability (limit to 10)
        result += "**Pokemon with this ability:**\n"
        pokemon_with_ability = data['pokemon'][:10]
        for p in pokemon_with_ability:
            result += f"• {p['pokemon']['name'].capitalize()}\n"
        
        if len(data['pokemon']) > 10:
            result += f"\n...and {len(data['pokemon']) - 10} more!"
        
        return result
    
    except Exception as e:
        logger.error(f"Failed to get ability {ability_name}", exc_info=e)
        raise ToolException(f"Could not find ability '{ability_name}'. Please check the ability name.") from e


@tool
async def compare_pokemon(
    state: Annotated[dict, InjectedState],
    pokemon1: str,
    pokemon2: str,
) -> str:
    """
    Compare two Pokemon side by side. Use this when the user wants to compare
    stats, types, or abilities of two Pokemon.
    
    Args:
        state: Current conversation state (injected)
        pokemon1: First Pokemon name
        pokemon2: Second Pokemon name
        
    Returns:
        Side-by-side comparison of the two Pokemon
    """
    try:
        client = get_pokeapi_client()
        data1 = await client.get_pokemon(pokemon1)
        data2 = await client.get_pokemon(pokemon2)
        
        result = f"**{data1['name'].capitalize()} vs {data2['name'].capitalize()}**\n\n"
        
        # Types
        types1 = ', '.join([t['type']['name'] for t in data1['types']]).capitalize()
        types2 = ', '.join([t['type']['name'] for t in data2['types']]).capitalize()
        result += f"**Types:** {types1} vs {types2}\n\n"
        
        # Stats comparison
        result += "**Base Stats:**\n"
        stat_names = ['hp', 'attack', 'defense', 'special-attack', 'special-defense', 'speed']
        
        for stat_name in stat_names:
            stat1 = next((s['base_stat'] for s in data1['stats'] if s['stat']['name'] == stat_name), 0)
            stat2 = next((s['base_stat'] for s in data2['stats'] if s['stat']['name'] == stat_name), 0)
            display_name = stat_name.replace('-', ' ').title()
            
            if stat1 > stat2:
                result += f"• {display_name}: **{stat1}** vs {stat2} ✓\n"
            elif stat2 > stat1:
                result += f"• {display_name}: {stat1} vs **{stat2}** ✓\n"
            else:
                result += f"• {display_name}: {stat1} = {stat2}\n"
        
        # Total base stats
        total1 = sum(s['base_stat'] for s in data1['stats'])
        total2 = sum(s['base_stat'] for s in data2['stats'])
        result += f"\n**Total Base Stats:** {total1} vs {total2}\n"
        
        return result
    
    except Exception as e:
        logger.error(f"Failed to compare {pokemon1} and {pokemon2}", exc_info=e)
        raise ToolException(f"Could not compare Pokemon. Please check both names are correct.") from e


# List of all tools
POKEMON_TOOLS = [
    get_pokemon_details,
    list_pokemon,
    get_pokemon_by_type,
    get_pokemon_ability,
    compare_pokemon,
]
