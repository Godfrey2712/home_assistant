import os
import requests
import asyncio
from dotenv import load_dotenv
from typing import Dict, Any, Optional, List, TypeVar, Callable, Awaitable, Union, cast

# Load environment variables
load_dotenv()

HA_URL = os.getenv("HA_URL_LOCAL", "")
HA_TOKEN = os.getenv("HA_TOKEN_LOCAL", "")

def get_ha_headers() -> dict:
    headers = {"Content-Type": "application/json"}
    if HA_TOKEN:
        headers["Authorization"] = f"Bearer {HA_TOKEN}"
    return headers

# -----------------------------
# Test 1: Direct Home Assistant API
# -----------------------------
def test_ha_connection():
    """Check if HA URL and token are valid via HTTP REST API"""
    url = f"{HA_URL}/api/"
    try:
        response = requests.get(url, headers=get_ha_headers(), timeout=5)
        if response.status_code == 200:
            print("✅ HA URL and token are valid!")
            print("Response:", response.json())
        elif response.status_code == 401:
            print("❌ Invalid token!")
        else:
            print(f"❌ Unexpected status code: {response.status_code}")
            print(response.text)
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to connect to HA: {e}")


# -----------------------------
# Test 2: MCP Server Resource
# -----------------------------
async def get_hass_version() -> str:
    """Get the Home Assistant version from the API"""
    url = f"{HA_URL}/api/config"
    try:
        response = requests.get(url, headers=get_ha_headers(), timeout=5)
        response.raise_for_status()
        data = response.json()
        return data.get("version", "unknown")
    except requests.exceptions.HTTPError as e:
        print(f"❌ HTTP error: {e}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Connection error: {e}")
    return "unknown"

# -----------------------------
# Function 3: Get all entity states
# -----------------------------
async def get_all_entity_states() -> Dict[str, Dict[str, Any]]:
    """Fetch all entity states from Home Assistant"""
    url = f"{HA_URL}/api/states"
    try:
        response = requests.get(url, headers=get_ha_headers(), timeout=5)
        response.raise_for_status()
        entities = response.json()
        # Map entity_id -> entity info
        return {entity["entity_id"]: entity for entity in entities}
    except requests.exceptions.HTTPError as e:
        print(f"❌ HTTP error: {e}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Connection error: {e}")
    return {}


# -----------------------------
# Main runner
# -----------------------------
async def main():

    print("\n--- Test 1: Direct HA API ---")
    test_ha_connection()
    
    version = await get_hass_version()
    print(f"Home Assistant version: {version}")

    entities = await get_all_entity_states()
    print(f"Total entities fetched: {len(entities)}")
    for entity_id, info in list(entities.items())[:5]:  # show first 5 for brevity
        print(f"{entity_id}: {info}")

asyncio.run(main())