
import os
import httpx
from mcp.server import MCPServer

mcp = MCPServer("Twiggy Genie")

API = "http://127.0.0.1:8001"

# Login token is read from environment.
def get_headers():
    token = os.getenv("TWIGGY_API_TOKEN")
    if not token:
        raise RuntimeError(
            "Please set TWIGGY_API_TOKEN before starting MCP server."
        )
    return {"Authorization": f"Bearer {token}"}

@mcp.tool()
async def search_restaurants(city: str) -> dict:
    """Search restaurants in a city."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{API}/restaurants",
            params={"city": city}
        )
        response.raise_for_status()
        return {"restaurants": response.json()}

@mcp.tool()
async def get_menu(restaurant_id: str) -> dict:
    """Get menu for a restaurant."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{API}/dishes",
            params={"restaurant_id": restaurant_id}
        )
        response.raise_for_status()
        return {"menu": response.json()}

@mcp.tool()
async def add_to_cart(dish_id: str, quantity: int = 1) -> dict:
    """Add a dish to the authenticated user's cart."""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API}/cart/add",
            json={"dish_id": dish_id, "quantity": quantity},
            headers=get_headers()
        )
        response.raise_for_status()
        return response.json()

@mcp.tool()
async def view_cart() -> dict:
    """View the authenticated user's cart."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{API}/cart",
            headers=get_headers()
        )
        response.raise_for_status()
        return response.json()

@mcp.tool()
async def preview_order(items: list[dict]) -> dict:
    """Preview an order before placing it."""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API}/orders/preview",
            json={"items": items},
            headers=get_headers()
        )
        response.raise_for_status()
        return response.json()

@mcp.tool()
async def place_order(items: list[dict], confirm: bool) -> dict:
    """Place an order only after explicit confirmation."""
    if confirm is not True:
        return {"message": "Order not placed. Confirmation required."}

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API}/orders",
            json={"items": items, "confirm": True},
            headers=get_headers()
        )
        response.raise_for_status()
        return response.json()

@mcp.tool()
async def track_order(order_id: int) -> dict:
    """Track an order and its delivery status."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{API}/orders/{order_id}/track",
            headers=get_headers()
        )
        response.raise_for_status()
        return response.json()

@mcp.tool()
async def cancel_order(order_id: int) -> dict:
    """Cancel an order belonging to the authenticated user."""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API}/orders/{order_id}/cancel",
            headers=get_headers()
        )
        response.raise_for_status()
        return response.json()

if __name__ == "__main__":
    mcp.run(transport="streamable-http", port=8002)