import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


# 1. Home and Health Tests
def test_home():
    response = client.get("/")
    assert response.status_code == 200

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


# 2. Restaurant Tests
def test_restaurants():
    response = client.get("/restaurants")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_restaurants_bengaluru():
    response = client.get("/restaurants?city=Bengaluru")
    assert response.status_code == 200
    assert all(r["city"].lower() == "bengaluru" for r in response.json())

def test_restaurants_city_case():
    response = client.get("/restaurants?city=bengaluru")
    assert response.status_code == 200

def test_restaurants_open():
    response = client.get("/restaurants?is_open=true")
    assert response.status_code == 200
    assert all(r["is_open"] for r in response.json())

def test_restaurants_rating():
    response = client.get("/restaurants?min_rating=4")
    assert response.status_code == 200
    assert all(r["rating"] >= 4 for r in response.json())

def test_search_restaurants():
    response = client.get("/search-restaurants?q=pizza")
    assert response.status_code == 200

def test_empty_restaurant_search():
    response = client.get("/search-restaurants?q=")
    assert response.status_code == 400


# 3. Dish Tests
def test_dishes():
    response = client.get("/dishes")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_veg_dishes():
    response = client.get("/dishes?veg_type=veg")
    assert response.status_code == 200
    assert all(d["veg_type"].lower() == "veg" for d in response.json())

def test_nonveg_dishes():
    response = client.get("/dishes?veg_type=nonveg")
    assert response.status_code == 200
    assert all(d["veg_type"].lower() == "nonveg" for d in response.json())

def test_egg_dishes():
    response = client.get("/dishes?veg_type=egg")
    assert response.status_code == 200
    assert all(d["veg_type"].lower() == "egg" for d in response.json())

def test_invalid_veg_type():
    response = client.get("/dishes?veg_type=invalid")
    assert response.status_code == 400

def test_jain_dishes():
    response = client.get("/dishes?jain_friendly=true")
    assert response.status_code == 200
    assert all(d["jain_friendly"] for d in response.json())

def test_budget_filter():
    response = client.get("/dishes?max_price=200")
    assert response.status_code == 200
    assert all(d["price"] <= 200 for d in response.json())

def test_spice_filter():
    response = client.get("/dishes?spice_level=1")
    assert response.status_code == 200
    assert all(d["spice_level"] == 1 for d in response.json())

def test_search_dishes():
    response = client.get("/search-dishes?q=paneer")
    assert response.status_code == 200


# 4. Recommendation Tests
def test_recommend_restaurants():
    response = client.get("/recommend-restaurants")
    assert response.status_code == 200

def test_recommend_dishes():
    response = client.get("/recommend-dishes")
    assert response.status_code == 200

def test_recommend_veg_dishes():
    response = client.get("/recommend-dishes?veg_type=veg")
    assert response.status_code == 200
    assert all(d["veg_type"].lower() == "veg" for d in response.json()["dishes"])

def test_recommend_budget():
    response = client.get("/recommend-dishes?max_price=300")
    assert response.status_code == 200
    assert all(d["price"] <= 300 for d in response.json()["dishes"])


# 5. AI Assistant Tests
def test_ai_assistant_empty_message():
    response = client.post("/ai-assistant", json={"message": ""})
    assert response.status_code == 400

def test_ai_assistant_vegetarian():
    response = client.post(
        "/ai-assistant",
        json={"message": "Find vegetarian food"}
    )
    assert response.status_code == 200
    assert response.json()["detected_preferences"]["veg_type"] == "veg"

def test_ai_assistant_nonveg():
    response = client.post(
        "/ai-assistant",
        json={"message": "Find nonveg food"}
    )
    assert response.status_code == 200
    assert response.json()["detected_preferences"]["veg_type"] == "nonveg"

def test_ai_assistant_budget():
    response = client.post(
        "/ai-assistant",
        json={"message": "Find food under 300"}
    )
    assert response.status_code == 200
    assert response.json()["detected_preferences"]["max_price"] == 300