
import json
import re
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import os

from auth import (
    router as auth_router,
    init_auth_db,
    get_current_user
)

app = FastAPI(
    title="Twiggy Genie API",
    description="AI Powered Food Ordering System",
    version="2.0.0"
)

init_auth_db()
app.include_router(auth_router)

app.add_middleware(
    CORSMiddleware,
  allow_origins=[
    "http://localhost:5173",
    "https://twiggy-genie-q6vbh4ghe-premikapunde.vercel.app",
    "https://twiggy-genie-five-psi.vercel.app",
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_PATH = Path(__file__).resolve().parent.parent
RESTAURANTS_PATH = Path(__file__).resolve().parent / "dataset" / "restaurants.json"
DISHES_PATH = Path(__file__).resolve().parent / "dataset" / "dishes.json"
DATABASE_PATH = Path("/tmp/orders.db") if os.getenv("VERCEL") else BASE_PATH / "backend" / "orders.db"


# ---------------- DATA LOADING ----------------

def load_restaurants():
    with open(RESTAURANTS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_dishes():
    with open(DISHES_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


# ---------------- DATABASE ----------------

def get_order_db():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():
    with get_order_db() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                restaurant_id TEXT,
                items TEXT,
                total REAL,
                status TEXT,
                created_at TEXT
            )
        """)

        columns = [
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(orders)"
            ).fetchall()
        ]

        if "user_id" not in columns:
            conn.execute(
                "ALTER TABLE orders ADD COLUMN user_id INTEGER"
            )

        conn.execute("""
            CREATE TABLE IF NOT EXISTS carts (
                user_id INTEGER PRIMARY KEY,
                items TEXT NOT NULL DEFAULT '[]',
                updated_at TEXT
            )
        """)


create_tables()


# ---------------- HOME AND HEALTH ----------------

@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie!",
        "status": "Backend is running successfully"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


# ---------------- RESTAURANTS ----------------

@app.get("/restaurants")
def get_restaurants(
    city: str = None,
    is_open: bool = None,
    min_rating: float = None
):
    restaurants = load_restaurants()

    if city:
        restaurants = [
            r for r in restaurants
            if r["city"].lower() == city.lower()
        ]

    if is_open is not None:
        restaurants = [
            r for r in restaurants
            if r["is_open"] == is_open
        ]

    if min_rating is not None:
        restaurants = [
            r for r in restaurants
            if r["rating"] >= min_rating
        ]

    return restaurants


@app.get("/search-restaurants")
def search_restaurants(q: str):
    query = q.strip().lower()

    if not query:
        raise HTTPException(400, "Please enter a search keyword")

    results = [
        r for r in load_restaurants()
        if query in r["name"].lower()
        or query in r["cuisine"].lower()
    ]

    return {
        "search_query": q,
        "total_results": len(results),
        "restaurants": results
    }


# ---------------- DISHES ----------------

@app.get("/dishes")
def get_dishes(
    restaurant_id: str = None,
    veg_type: str = None,
    jain_friendly: bool = None,
    max_price: float = None,
    spice_level: int = None
):
    dishes = load_dishes()

    if veg_type:
        if veg_type.lower() not in ["veg", "egg", "nonveg"]:
            raise HTTPException(
                400, "Invalid veg_type. Use veg, egg or nonveg."
            )

        dishes = [
            d for d in dishes
            if d["veg_type"].lower() == veg_type.lower()
        ]

    if restaurant_id:
        dishes = [
            d for d in dishes
            if d["restaurant_id"].lower() == restaurant_id.lower()
        ]

    if jain_friendly is not None:
        dishes = [
            d for d in dishes
            if d["jain_friendly"] == jain_friendly
        ]

    if max_price is not None:
        dishes = [
            d for d in dishes
            if d["price"] <= max_price
        ]

    if spice_level is not None:
        dishes = [
            d for d in dishes
            if d["spice_level"] == spice_level
        ]

    return dishes


@app.get("/search-dishes")
def search_dishes(q: str):
    dishes = [
        d for d in load_dishes()
        if q.lower() in d["name"].lower()
    ]

    return {
        "search_query": q,
        "total_results": len(dishes),
        "dishes": dishes
    }


# ---------------- RECOMMENDATIONS ----------------

@app.get("/recommend-restaurants")
def recommend_restaurants(min_rating: float = 4.0):
    recommended = [
        r for r in load_restaurants()
        if r["rating"] >= min_rating and r["is_open"]
    ]

    recommended.sort(
        key=lambda x: x["rating"],
        reverse=True
    )

    return {
        "message": "Recommended Restaurants",
        "total_results": len(recommended),
        "restaurants": recommended
    }


@app.get("/recommend-dishes")
def recommend_dishes(
    veg_type: str = None,
    max_price: float = None,
    min_rating: float = 4.0
):
    dishes = [
        d for d in load_dishes()
        if d["rating"] >= min_rating
    ]

    if veg_type:
        dishes = [
            d for d in dishes
            if d["veg_type"].lower() == veg_type.lower()
        ]

    if max_price is not None:
        dishes = [
            d for d in dishes
            if d["price"] <= max_price
        ]

    dishes.sort(
        key=lambda x: x["rating"],
        reverse=True
    )

    return {
        "message": "Recommended Dishes",
        "total_results": len(dishes),
        "dishes": dishes
    }


# ---------------- AI ASSISTANT ----------------

class AssistantRequest(BaseModel):
    message: str


@app.post("/ai-assistant")
def ai_food_assistant(request: AssistantRequest):
    message = request.message.lower().strip()

    if not message:
        raise HTTPException(400, "Please enter your food preference.")

    dishes = load_dishes()
    restaurants = load_restaurants()

    restaurant_map = {r["id"]: r for r in restaurants}

    veg_type = None
    jain_friendly = None
    max_price = None
    max_spice = None
    min_rating = None

    if any(w in message for w in ["nonveg", "non-veg", "chicken", "mutton"]):
        veg_type = "nonveg"
    elif "egg" in message:
        veg_type = "egg"
    elif any(w in message for w in ["veg", "vegetarian", "शाकाहारी"]):
        veg_type = "veg"

    if "jain" in message or "जैन" in message:
        if veg_type == "nonveg":
            raise HTTPException(
                status_code=400,
                detail="Jain-friendly food must be vegetarian. Please choose vegetarian food."
            )

        jain_friendly = True
        veg_type = "veg"

    if any(w in message for w in ["less spicy", "mild", "कम मसाले", "कम तीखा"]):
        max_spice = 2

    price_match = re.search(
        r"(?:₹|rs\.?\s*|under\s+|below\s+|within\s+|कम\s*)(\d+)",
        message
    )

    if not price_match:
        price_match = re.search(
            r"(\d+)\s*(?:के अंदर|तक|रुपये)",
            message
        )

    if price_match:
        max_price = float(price_match.group(1))

    rating_match = re.search(
        r"(?:rating|rated)\s*(?:above|over|at least|of)?\s*(\d+(?:\.\d+)?)",
        message
    )

    if rating_match:
        min_rating = float(rating_match.group(1))

    results = dishes

    if veg_type:
        results = [
            d for d in results
            if d["veg_type"].lower() == veg_type
        ]

    if jain_friendly is not None:
        results = [
            d for d in results
            if d["jain_friendly"] == jain_friendly
        ]

    if max_price is not None:
        results = [
            d for d in results
            if d["price"] <= max_price
        ]

    if max_spice is not None:
        results = [
            d for d in results
            if d["spice_level"] <= max_spice
        ]

    if min_rating is not None:
        results = [
            d for d in results
            if restaurant_map.get(
                d["restaurant_id"], {}
            ).get("rating", 0) >= min_rating
        ]

    stop_words = {
        "want", "food", "under", "above", "with", "show",
        "give", "some", "less", "spicy", "rated", "rating",
        "restaurant", "restaurants", "best", "good", "find",
        "please", "near", "me", "the", "for", "and"
    }

    food_words = [
        word for word in re.findall(r"[a-z]+", message)
        if len(word) >= 4 and word not in stop_words
    ]

    matching_food = [
        d for d in results
        if any(word in d["name"].lower() for word in food_words)
    ]

    if matching_food:
        results = matching_food

    results.sort(
        key=lambda d: d["rating"],
        reverse=True
    )

    recommendations = []

    for dish in results[:10]:
        restaurant = restaurant_map.get(
            dish["restaurant_id"], {}
        )

        recommendations.append({
            "dish_name": dish["name"],
            "price": dish["price"],
            "rating": dish["rating"],
            "veg_type": dish["veg_type"],
            "jain_friendly": dish["jain_friendly"],
            "spice_level": dish["spice_level"],
            "restaurant_name": restaurant.get("name"),
            "restaurant_rating": restaurant.get("rating"),
            "city": restaurant.get("city")
        })

    if not recommendations:
        return {
            "message": "Sorry, no dishes match your preferences. Please increase your budget or change your filters.",
            "customer_query": request.message,
            "detected_preferences": {
                "veg_type": veg_type,
                "jain_friendly": jain_friendly,
                "max_price": max_price,
                "max_spice_level": max_spice,
                "min_rating": min_rating
            },
            "total_results": 0,
            "recommendations": []
        }

    return {
        "message": "Here are your food recommendations!",
        "customer_query": request.message,
        "detected_preferences": {
            "veg_type": veg_type,
            "jain_friendly": jain_friendly,
            "max_price": max_price,
            "max_spice_level": max_spice,
            "min_rating": min_rating
        },
        "total_results": len(results),
        "recommendations": recommendations
    }

# ---------------- CART AND ORDER MODELS ----------------

class CartItem(BaseModel):
    dish_id: str
    quantity: int = Field(ge=1, le=20)


class CartRequest(BaseModel):
    items: list[CartItem]


class AddCartRequest(BaseModel):
    dish_id: str
    quantity: int = Field(default=1, ge=1, le=20)


class OrderRequest(BaseModel):
    items: list[CartItem]
    confirm: bool = False


# ---------------- CART HELPERS ----------------

def get_cart_items(user_id):
    with get_order_db() as conn:
        row = conn.execute(
            "SELECT items FROM carts WHERE user_id = ?",
            (user_id,)
        ).fetchone()

    return json.loads(row["items"]) if row else []


def save_cart(user_id, items):
    with get_order_db() as conn:
        conn.execute("""
            INSERT INTO carts (user_id, items, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id)
            DO UPDATE SET items = excluded.items,
                          updated_at = excluded.updated_at
        """, (
            user_id,
            json.dumps(items),
            datetime.now(timezone.utc).isoformat()
        ))


def calculate_cart(items):
    dishes = load_dishes()
    restaurants = load_restaurants()

    dish_map = {d["id"]: d for d in dishes}
    restaurant_map = {r["id"]: r for r in restaurants}

    if not items:
        raise HTTPException(400, "Cart is empty")

    cart_details = []
    total = 0
    restaurant_ids = set()

    for item in items:
        dish = dish_map.get(item.dish_id)

        if not dish:
            raise HTTPException(
                404,
                f"Dish {item.dish_id} not found"
            )

        if item.quantity < 1 or item.quantity > 20:
            raise HTTPException(
                400,
                "Quantity must be between 1 and 20"
            )

        restaurant_ids.add(dish["restaurant_id"])

        item_total = dish["price"] * item.quantity
        total += item_total

        cart_details.append({
            "dish_id": dish["id"],
            "name": dish["name"],
            "price": dish["price"],
            "quantity": item.quantity,
            "item_total": item_total
        })

    if len(restaurant_ids) > 1:
        raise HTTPException(
            400,
            "Please select dishes from one restaurant only"
        )

    restaurant_id = next(iter(restaurant_ids))
    restaurant = restaurant_map.get(restaurant_id)

    if not restaurant:
        raise HTTPException(404, "Restaurant not found")

    if not restaurant.get("is_open", False):
        raise HTTPException(
            400,
            "This restaurant is currently closed"
        )

    return cart_details, total, restaurant_id


# ---------------- ADD TO CART ----------------

@app.post("/cart/add")
def add_to_cart(
    request: AddCartRequest,
    user=Depends(get_current_user)
):
    items = get_cart_items(user["id"])

    existing = next(
        (
            item for item in items
            if item["dish_id"] == request.dish_id
        ),
        None
    )

    if existing:
        existing["quantity"] += request.quantity

        if existing["quantity"] > 20:
            raise HTTPException(400, "Maximum quantity is 20")
    else:
        items.append({
            "dish_id": request.dish_id,
            "quantity": request.quantity
        })

    cart, total, restaurant_id = calculate_cart(
        [CartItem(**item) for item in items]
    )

    save_cart(user["id"], items)

    return {
        "message": "Item added to cart",
        "restaurant_id": restaurant_id,
        "items": cart,
        "total": total
    }


# ---------------- VIEW CART ----------------

@app.get("/cart")
def view_cart(user=Depends(get_current_user)):
    items = get_cart_items(user["id"])

    if not items:
        return {
            "message": "Your cart is empty",
            "items": [],
            "total": 0
        }

    cart, total, restaurant_id = calculate_cart(
        [CartItem(**item) for item in items]
    )

    return {
        "restaurant_id": restaurant_id,
        "items": cart,
        "total": total
    }


# ---------------- REMOVE CART ITEM ----------------

@app.delete("/cart/{dish_id}")
def remove_cart_item(
    dish_id: str,
    user=Depends(get_current_user)
):
    items = get_cart_items(user["id"])

    updated = [
        item for item in items
        if item["dish_id"] != dish_id
    ]

    if len(updated) == len(items):
        raise HTTPException(404, "Dish not found in cart")

    save_cart(user["id"], updated)

    return {
        "message": "Item removed from cart",
        "remaining_items": updated
    }


# ---------------- CLEAR CART ----------------

@app.delete("/cart")
def clear_cart(user=Depends(get_current_user)):
    save_cart(user["id"], [])

    return {"message": "Cart cleared successfully"}


# ---------------- ORDER PREVIEW ----------------

@app.post("/orders/preview")
def preview_order(
    request: CartRequest,
    user=Depends(get_current_user)
):
    cart, total, restaurant_id = calculate_cart(request.items)

    return {
        "message": "Order preview generated",
        "confirmation_required": total >= 2000,
        "restaurant_id": restaurant_id,
        "items": cart,
        "total": total,
        "payment_status": "Not paid"
    }


# ---------------- PLACE ORDER ----------------

@app.post("/orders")
def place_order(
    request: OrderRequest,
    user=Depends(get_current_user)
):
    cart, total, restaurant_id = calculate_cart(request.items)

    if total >= 2000 and request.confirm is not True:
        raise HTTPException(
            400,
            "Order of ₹2000 or more requires explicit confirmation"
        )

    if request.confirm is not True:
        raise HTTPException(
            400,
            "Please confirm the order first"
        )

    with get_order_db() as conn:
        cursor = conn.execute("""
            INSERT INTO orders
            (restaurant_id, items, total, status, created_at, user_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            restaurant_id,
            json.dumps(cart),
            total,
            "Confirmed",
            datetime.now(timezone.utc).isoformat(),
            user["id"]
        ))

        order_id = cursor.lastrowid

    save_cart(user["id"], [])

    return {
        "message": "Order placed successfully",
        "order_id": order_id,
        "restaurant_id": restaurant_id,
        "items": cart,
        "total": total,
        "status": "Confirmed",
        "payment_status": "Not paid (Demo)"
    }


# ---------------- GET ORDER ----------------

@app.get("/orders/{order_id}")
def get_order(
    order_id: int,
    user=Depends(get_current_user)
):
    with get_order_db() as conn:
        order = conn.execute(
            """
            SELECT * FROM orders
            WHERE id = ? AND user_id = ?
            """,
            (order_id, user["id"])
        ).fetchone()

    if not order:
        raise HTTPException(
            404,
            "Order not found for this user"
        )

    return {
        "order_id": order["id"],
        "restaurant_id": order["restaurant_id"],
        "items": json.loads(order["items"]),
        "total": order["total"],
        "status": order["status"],
        "created_at": order["created_at"]
    }


# ---------------- CANCEL ORDER ----------------

@app.post("/orders/{order_id}/cancel")
def cancel_order(
    order_id: int,
    user=Depends(get_current_user)
):
    with get_order_db() as conn:
        order = conn.execute(
            """
            SELECT * FROM orders
            WHERE id = ? AND user_id = ?
            """,
            (order_id, user["id"])
        ).fetchone()

        if not order:
            raise HTTPException(404, "Order not found")

        if order["status"] == "Cancelled":
            raise HTTPException(
                400,
                "Order already cancelled"
            )

        if order["status"] != "Confirmed":
            raise HTTPException(
                400,
                "Only confirmed orders can be cancelled"
            )

        conn.execute(
            """
            UPDATE orders
            SET status = ?
            WHERE id = ? AND user_id = ?
            """,
            ("Cancelled", order_id, user["id"])
        )

    return {
        "message": "Order cancelled successfully",
        "order_id": order_id,
        "status": "Cancelled"
    }


# ---------------- ORDER TRACKING WITH ETA ----------------

@app.get("/orders/{order_id}/track")
def track_order(
    order_id: int,
    user=Depends(get_current_user)
):
    with get_order_db() as conn:
        order = conn.execute(
            """
            SELECT status, created_at
            FROM orders
            WHERE id = ? AND user_id = ?
            """,
            (order_id, user["id"])
        ).fetchone()

        if not order:
            raise HTTPException(
                status_code=404,
                detail="Order not found for this user"
            )

        status = order["status"]
        created_at = order["created_at"]

        if status == "Cancelled":
            return {
                "order_id": order_id,
                "status": "Cancelled",
                "message": "This order has been cancelled",
                "estimated_delivery_minutes": 0
            }

        order_time = datetime.fromisoformat(
            created_at.replace("Z", "+00:00")
        )

        if order_time.tzinfo is None:
            order_time = order_time.replace(
                tzinfo=timezone.utc
            )

        current_time = datetime.now(timezone.utc)

        elapsed_minutes = (
            current_time - order_time
        ).total_seconds() / 60

        if elapsed_minutes < 5:
            new_status = "Preparing"
        elif elapsed_minutes < 20:
            new_status = "Out for Delivery"
        else:
            new_status = "Delivered"

        eta = max(0, round(20 - elapsed_minutes))

        conn.execute(
            """
            UPDATE orders
            SET status = ?
            WHERE id = ? AND user_id = ?
            """,
            (new_status, order_id, user["id"])
        )

    return {
        "order_id": order_id,
        "status": new_status,
        "estimated_delivery_minutes": eta,
        "message": "Order tracking successful"
    }
