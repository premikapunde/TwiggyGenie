import json
from pathlib import Path
from fastapi import FastAPI, HTTPException
import re
from pydantic import BaseModel
import sqlite3
from datetime import datetime
from fastapi.middleware.cors import CORSMiddleware
from backend.auth import router as auth_router, init_auth_db


app = FastAPI(
   
    title="Twiggy Genie API",
    description="AI Powered Food Ordering System",
    version="1.0.0"
)
init_auth_db()
app.include_router(auth_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Dataset file locations
BASE_PATH = Path(__file__).resolve().parent.parent
RESTAURANTS_PATH = BASE_PATH / "dataset" / "restaurants.json"
DISHES_PATH = BASE_PATH / "dataset" / "dishes.json"


# Load restaurant data
def load_restaurants():
    with open(RESTAURANTS_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


# Home API
@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie!",
        "status": "Backend is running successfully"
    }


# Health Check API
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# Get restaurants with multiple filters
@app.get("/restaurants")
def get_restaurants(
    city: str = None,
    is_open: bool = None,
    min_rating: float = None
):
    try:
        restaurants = load_restaurants()

        # Filter by city
        if city:
            restaurants = [
                r for r in restaurants
                if r["city"].lower() == city.lower()
            ]

        # Filter by open/closed status
        if is_open is not None:
            restaurants = [
                r for r in restaurants
                if r["is_open"] == is_open
            ]

        # Filter by minimum rating
        if min_rating is not None:
            restaurants = [
                r for r in restaurants
                if r["rating"] >= min_rating
            ]

        return restaurants

    except FileNotFoundError:
        raise HTTPException(
            status_code=500,
            detail="Restaurant dataset not found"
        )

# Search restaurants by name or cuisine
@app.get("/search-restaurants")
def search_restaurants(q: str):

    try:
        restaurants = load_restaurants()

        query = q.strip().lower()

        if not query:
            raise HTTPException(
                status_code=400,
                detail="Please enter a search keyword"
            )

        results = [
            r for r in restaurants
            if query in r["name"].lower()
            or query in r["cuisine"].lower()
        ]

        return {
            "search_query": q,
            "total_results": len(results),
            "restaurants": results
        }

    except FileNotFoundError:
        raise HTTPException(
            status_code=500,
            detail="Restaurant dataset not found"
        )


# Get dishes with multiple filters
@app.get("/dishes")
def get_dishes(
    restaurant_id: str = None,
    veg_type: str = None,
    jain_friendly: bool = None,
    max_price: float = None,
    spice_level: int = None
):
    try:
        with open(DISHES_PATH, "r", encoding="utf-8") as file:
            dishes = json.load(file)

        # Filter by veg type
        if veg_type:
            if veg_type.lower() not in ["veg", "egg", "nonveg"]:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid veg_type. Use veg, egg or nonveg."
                )

            dishes = [
                d for d in dishes
                if d["veg_type"].lower() == veg_type.lower()
            ]

        # Filter by restaurant ID
        if restaurant_id:
            dishes = [
                d for d in dishes
                if d["restaurant_id"].lower() == restaurant_id.lower()
            ]

        # Filter Jain-friendly dishes
        if jain_friendly is not None:
            dishes = [
                d for d in dishes
                if d["jain_friendly"] == jain_friendly
            ]

        # Filter by maximum price
        if max_price is not None:
            dishes = [
                d for d in dishes
                if d["price"] <= max_price
            ]

        # Filter by spice level
        if spice_level is not None:
            dishes = [
                d for d in dishes
                if d["spice_level"] == spice_level
            ]

        return dishes

    except FileNotFoundError:
        raise HTTPException(
            status_code=500,
            detail="Dish dataset not found"
        )
# Search dishes by name
@app.get("/search-dishes")
def search_dishes(q: str):

    try:
        with open(DISHES_PATH, "r", encoding="utf-8") as file:
            dishes = json.load(file)

        results = [
            dish for dish in dishes
            if q.lower() in dish["name"].lower()
        ]

        return {
            "search_query": q,
            "total_results": len(results),
            "dishes": results
        }

    except FileNotFoundError:
        raise HTTPException(
            status_code=500,
            detail="Dish dataset not found"
        )
    # Restaurant Recommendation API
@app.get("/recommend-restaurants")
def recommend_restaurants(min_rating: float = 4.0):

    try:
        restaurants = load_restaurants()

        recommended = [
            r for r in restaurants
            if r["rating"] >= min_rating
            and r["is_open"] == True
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

    except FileNotFoundError:
        raise HTTPException(
            status_code=500,
            detail="Restaurant dataset not found"
        )
    # Dish Recommendation API
@app.get("/recommend-dishes")
def recommend_dishes(
    veg_type: str = None,
    max_price: float = None,
    min_rating: float = 4.0
):
    try:
        with open(DISHES_PATH, "r", encoding="utf-8") as file:
            dishes = json.load(file)

        recommended = [
            d for d in dishes
            if d["rating"] >= min_rating
        ]

        if veg_type:
            recommended = [
                d for d in recommended
                if d["veg_type"].lower() == veg_type.lower()
            ]

        if max_price is not None:
            recommended = [
                d for d in recommended
                if d["price"] <= max_price
            ]

        recommended.sort(
            key=lambda x: x["rating"],
            reverse=True
        )

        return {
            "message": "Recommended Dishes",
            "total_results": len(recommended),
            "dishes": recommended
        }

    except FileNotFoundError:
        raise HTTPException(
            status_code=500,
            detail="Dish dataset not found"
        )
    

# ---------------- AI FOOD ASSISTANT ----------------

class AssistantRequest(BaseModel):
    message: str


def load_dishes():
    with open(DISHES_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


@app.post("/ai-assistant")
def ai_food_assistant(request: AssistantRequest):

    message = request.message.lower().strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Please enter your food preference."
        )

    dishes = load_dishes()
    restaurants = load_restaurants()

    # Restaurant lookup
    restaurant_map = {
        r["id"]: r for r in restaurants
    }

    # Read customer preferences
    veg_type = None
    jain_friendly = None
    max_price = None
    max_spice = None
    min_rating = None

    # Detect food type
    if any(word in message for word in [
        "nonveg", "non-veg", "chicken", "mutton"
    ]):
        veg_type = "nonveg"

    elif "egg" in message:
        veg_type = "egg"

    elif any(word in message for word in [
        "veg", "vegetarian", "शाकाहारी"
    ]):
        veg_type = "veg"

    # Detect Jain preference
    if "jain" in message or "जैन" in message:
        jain_friendly = True
        veg_type = "veg"

    # Detect spice preference
    if any(word in message for word in [
        "less spicy", "mild", "कम मसाले", "कम तीखा"
    ]):
        max_spice = 2

    # Detect budget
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

    # Detect minimum restaurant rating
    rating_match = re.search(
        r"(?:rating|rated)\s*(?:above|over|at least|of)?\s*(\d+(?:\.\d+)?)",
        message
    )

    if rating_match:
        min_rating = float(rating_match.group(1))

    # Filter dishes
    results = dishes

    if veg_type:
        results = [
            d for d in results
            if d.get("veg_type", "").lower() == veg_type
        ]

    if jain_friendly is not None:
        results = [
            d for d in results
            if d.get("jain_friendly") == jain_friendly
        ]

    if max_price is not None:
        results = [
            d for d in results
            if d.get("price", 0) <= max_price
        ]

    if max_spice is not None:
        results = [
            d for d in results
            if d.get("spice_level", 0) <= max_spice
        ]

    # Filter by restaurant rating
    if min_rating is not None:
        results = [
            d for d in results
            if restaurant_map.get(
                d.get("restaurant_id"), {}
            ).get("rating", 0) >= min_rating
        ]

    # Match food name
    stop_words = {
        "want", "food", "under", "above", "with",
        "show", "give", "some", "less", "spicy",
        "rated", "rating", "restaurant", "restaurants",
        "best", "good", "find", "me", "the", "for",
        "and", "near", "please"
    }

    food_words = [
        word for word in re.findall(r"[a-z]+", message)
        if len(word) >= 4 and word not in stop_words
    ]

    matching_food = [
        d for d in results
        if any(
            word in d.get("name", "").lower()
            for word in food_words
        )
    ]

    if matching_food:
        results = matching_food

    # Sort by dish rating
    results = sorted(
        results,
        key=lambda d: d.get("rating", 0),
        reverse=True
    )

    # Prepare recommendations
    recommendations = []

    for dish in results[:10]:

        restaurant = restaurant_map.get(
            dish.get("restaurant_id"), {}
        )

        recommendations.append({
            "dish_name": dish.get("name"),
            "price": dish.get("price"),
            "rating": dish.get("rating"),
            "veg_type": dish.get("veg_type"),
            "jain_friendly": dish.get("jain_friendly"),
            "spice_level": dish.get("spice_level"),
            "restaurant_name": restaurant.get("name"),
            "restaurant_rating": restaurant.get("rating"),
            "city": restaurant.get("city")
        })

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
# ---------------- ORDER MANAGEMENT ----------------

DATABASE_PATH = BASE_PATH / "backend" / "orders.db"


class CartItem(BaseModel):
    dish_id: str
    quantity: int


class CartRequest(BaseModel):
    items: list[CartItem]


class OrderRequest(BaseModel):
    items: list[CartItem]
    confirm: bool = False


def create_order_table():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            restaurant_id TEXT,
            items TEXT,
            total REAL,
            status TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


create_order_table()


def calculate_cart(items):
    dishes = load_dishes()
    dish_map = {dish["id"]: dish for dish in dishes}

    cart_details = []
    total = 0
    restaurant_ids = set()

    for item in items:
        if item.quantity < 1 or item.quantity > 20:
            raise HTTPException(
                status_code=400,
                detail="Quantity must be between 1 and 20"
            )

        dish = dish_map.get(item.dish_id)

        if not dish:
            raise HTTPException(
                status_code=404,
                detail=f"Dish {item.dish_id} not found"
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
            status_code=400,
            detail="Please select dishes from one restaurant only"
        )

    return cart_details, total, next(iter(restaurant_ids))


@app.post("/orders/preview")
def preview_order(request: CartRequest):
    if not request.items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    cart, total, restaurant_id = calculate_cart(request.items)

    return {
        "message": "Order preview generated",
        "restaurant_id": restaurant_id,
        "items": cart,
        "total": total,
        "payment_status": "Not paid"
    }


@app.post("/orders")
def place_order(request: OrderRequest):
    if not request.items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    if request.confirm is not True:
        raise HTTPException(
            status_code=400,
            detail="Please confirm the order first"
        )

    cart, total, restaurant_id = calculate_cart(request.items)

    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO orders
        (restaurant_id, items, total, status, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        restaurant_id,
        json.dumps(cart),
        total,
        "Confirmed",
        datetime.now().isoformat()
    ))

    order_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return {
        "message": "Order placed successfully",
        "order_id": order_id,
        "restaurant_id": restaurant_id,
        "items": cart,
        "total": total,
        "status": "Confirmed",
        "payment_status": "Not paid (Demo)"
    }


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM orders WHERE id = ?",
        (order_id,)
    )

    order = cursor.fetchone()
    conn.close()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    return {
        "order_id": order[0],
        "restaurant_id": order[1],
        "items": json.loads(order[2]),
        "total": order[3],
        "status": order[4],
        "created_at": order[5]
    }
