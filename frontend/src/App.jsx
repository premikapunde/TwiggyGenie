import { useState, useEffect } from "react";
import "./App.css";

const API = "https://twiggy-genie-83sg-jhrk17o8x-premikapunde.vercel.app";

function App() {
  const [city, setCity] = useState("Bengaluru");
  const [restaurants, setRestaurants] = useState([]);
  const [dishes, setDishes] = useState([]);
  const [selectedRestaurant, setSelectedRestaurant] = useState("");
  const [cart, setCart] = useState([]);
  const [message, setMessage] = useState("");
  const [answer, setAnswer] = useState(null);
  const [preview, setPreview] = useState(null);
  const [order, setOrder] = useState(null);
  const [tracking, setTracking] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
const [token, setToken] = useState(
  localStorage.getItem("twiggy_token") || ""
);
const [authMode, setAuthMode] = useState("login");
const [authName, setAuthName] = useState("");
const [authEmail, setAuthEmail] = useState("");
const [authPassword, setAuthPassword] = useState("");
const [profile, setProfile] = useState(null);
  // Common API response handler
  async function getResponse(url, options = {}) {
    const response = await fetch(url, options);
    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail || `Request failed: ${response.status}`
      );
    }

    return data;
  }
// Login and Register
async function handleAuth(e) {
  e.preventDefault();
  setError("");
  setLoading(true);

  try {
    const endpoint =
      authMode === "register" ? "/api/auth/register" : "/api/auth/login";

    const body =
      authMode === "register"
        ? { name: authName, email: authEmail, password: authPassword }
        : { email: authEmail, password: authPassword };

    const data = await getResponse(`${API}${endpoint}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });

    localStorage.setItem("twiggy_token", data.token);
    setToken(data.token);
    setMessage(data.message || "Login successful!");
    setAuthPassword("");
  } catch (err) {
    setError(err.message);
  } finally {
    setLoading(false);
  }
}
// Load user profile
async function loadProfile(authToken = token) {
  if (!authToken) return;

  try {
    const data = await getResponse(`${API}/api/profile`, {
      headers: {
        Authorization: `Bearer ${authToken}`,
      },
    });

    setProfile(data);
  } catch (err) {
    setError(err.message);
  }
}

// Logout
function handleLogout() {
  localStorage.removeItem("twiggy_token");
  setToken("");
  setProfile(null);
  setMessage("Logged out successfully");
}
useEffect(() => {
  if (token) {
    loadProfile(token);
  }
}, [token]);
  // Load restaurants
  async function loadRestaurants() {
    try {
      setLoading(true);
      setError("");

      const data = await getResponse(
        `${API}/restaurants?city=${encodeURIComponent(city.trim())}`
      );

      const list = Array.isArray(data)
        ? data
        : Array.isArray(data.restaurants)
        ? data.restaurants
        : [];

      setRestaurants(list);
      setDishes([]);
      setSelectedRestaurant("");
      setPreview(null);

      if (list.length === 0) {
        setError("Is city mein restaurants nahi mile.");
      }
    } catch (err) {
      setError("Restaurant Error: " + err.message);
    } finally {
      setLoading(false);
    }
  }

  // Load dishes
  async function loadDishes(restaurantId = null) {
    try {
      setLoading(true);
      setError("");

      const url = restaurantId
        ? `${API}/dishes?restaurant_id=${encodeURIComponent(restaurantId)}`
        : `${API}/dishes`;

      console.log("Loading dishes:", url);

      const data = await getResponse(url);

      const allDishes = Array.isArray(data)
        ? data
        : Array.isArray(data.dishes)
        ? data.dishes
        : [];

      console.log("Dishes received:", allDishes.length);

      setDishes(
        restaurantId
          ? allDishes
          : allDishes.slice(0, 50)
      );

      setSelectedRestaurant(restaurantId || "");
      setTimeout(() => {
  document.getElementById("available-dishes")
    ?.scrollIntoView({
      behavior: "smooth",
      block: "start"
    });
}, 100);

      if (allDishes.length === 0) {
        setError("Is restaurant ke liye dishes nahi mili.");
      }
    } catch (err) {
      console.error("Dishes Error:", err);
      setError("Dishes Error: " + err.message);
      setDishes([]);
    } finally {
      setLoading(false);
    }
  }

  // Add dish to cart
  function addToCart(dish) {
    setCart((oldCart) => {
      const existing = oldCart.find(
        (item) => item.dish_id === dish.id
      );

      if (existing) {
        return oldCart.map((item) =>
          item.dish_id === dish.id
            ? {
                ...item,
                quantity: item.quantity + 1,
              }
            : item
        );
      }

      return [
        ...oldCart,
        {
          dish_id: dish.id,
          quantity: 1,
          name: dish.name,
          price: dish.price,
        },
      ];
    });

    setPreview(null);
    setOrder(null);
  }

  // Remove dish from cart
  function removeFromCart(dishId) {
    setCart((oldCart) =>
      oldCart.filter((item) => item.dish_id !== dishId)
    );

    setPreview(null);
  }

  // AI Assistant
  async function askAssistant() {
    if (!message.trim()) {
      alert("Please enter your food preference.");
      return;
    }

    try {
      setLoading(true);
      setError("");
      setAnswer(null);

      const data = await getResponse(`${API}/ai-assistant`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message: message.trim(),
        }),
      });

      setAnswer(data);
    } catch (err) {
      setError("Assistant Error: " + err.message);
    } finally {
      setLoading(false);
    }
  }

  // Preview order
  async function previewOrder() {
    if (cart.length === 0) {
      alert("Pehle cart mein dishes add karo.");
      return;
    }

    try {
      setLoading(true);
      setError("");
      setPreview(null);

      const data = await getResponse(`${API}/orders/preview`, {
  method: "POST",
headers: {
  "Content-Type": "application/json",
  Authorization: `Bearer ${token}`,
},
        body: JSON.stringify({
          items: cart.map(({ dish_id, quantity }) => ({
            dish_id,
            quantity,
          })),
        }),
      });

      setPreview(data);
    } catch (err) {
      setError("Order Preview Error: " + err.message);
    } finally {
      setLoading(false);
    }
  }

  // Confirm demo order
  async function confirmOrder() {
    if (!preview) return;

    const confirmed = window.confirm(
      "Are you sure you want to confirm this demo order?"
    );

    if (!confirmed) return;

    try {
      setLoading(true);
      setError("");

      const data = await getResponse(`${API}/orders`, {
        method: "POST",
        headers: {
  "Content-Type": "application/json",
  Authorization: `Bearer ${token}`,
},
        body: JSON.stringify({
          items: cart.map(({ dish_id, quantity }) => ({
            dish_id,
            quantity,
          })),
          confirm: true,
        }),
      });

      setOrder(data);
      setCart([]);
      setPreview(null);
    } catch (err) {
      setError("Order Error: " + err.message);
    } finally {
      setLoading(false);
    }
  }
  // Track Order
async function trackOrder() {
  if (!order?.order_id) {
    alert("Please confirm an order first.");
    return;
  }

  try {
    setLoading(true);
    setError("");
    setTracking(null);

    const data = await getResponse(
      `${API}/orders/${order.order_id}/track`,
      {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    setTracking(data);
  } catch (err) {
    setError("Tracking Error: " + err.message);
  } finally {
    setLoading(false);
  }
}
// Cancel Order
async function cancelOrder() {
  if (!order?.order_id) {
    alert("No order found.");
    return;
  }

  const confirmed = window.confirm(
    "Are you sure you want to cancel this order?"
  );

  if (!confirmed) return;

  try {
    setLoading(true);
    setError("");

    const data = await getResponse(
      `${API}/orders/${order.order_id}/cancel`,
      {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    setOrder((oldOrder) => ({
      ...oldOrder,
      status: data.status,
    }));

    setTracking(data);
    alert(data.message);

  } catch (err) {
    setError("Cancel Order Error: " + err.message);
  } finally {
    setLoading(false);
  }
}

  const cartTotal = cart.reduce(
    (total, item) => total + item.price * item.quantity,
    0
  );

  return (
    <div className="app">

      {/* Navbar */}
     {/* Navbar */}
<header className="navbar">
  <h2>🍽️ Twiggy Genie</h2>
  <span>AI Food Ordering System</span>

  {token ? (
    <div>
      <span>
        Welcome, {profile?.name || "User"}
      </span>
      <button onClick={handleLogout}>
        Logout
      </button>
    </div>
  ) : (
    <span>Please Login or Register</span>
  )}
</header>

{/* Login and Register */}
{!token && (
  <section className="section">
    <h2>Login / Register</h2>

    <div className="assistant">
      <button onClick={() => setAuthMode("login")}>
        Login
      </button>

      <button onClick={() => setAuthMode("register")}>
        Register
      </button>
    </div>

    <form onSubmit={handleAuth}>
      {authMode === "register" && (
        <input
          value={authName}
          onChange={(e) => setAuthName(e.target.value)}
          placeholder="Enter your name"
          required
        />
      )}

      <input
        type="email"
        value={authEmail}
        onChange={(e) => setAuthEmail(e.target.value)}
        placeholder="Enter email"
        required
      />

      <input
        type="password"
        value={authPassword}
        onChange={(e) => setAuthPassword(e.target.value)}
        placeholder="Enter password"
        required
      />

      <button type="submit" disabled={loading}>
        {loading ? "Please wait..." : authMode === "login" ? "Login" : "Create Account"}
      </button>
    </form>
  </section>
)}

      {/* Hero Section */}
      <section className="hero">
        <h1>Your Food, Your Choice!</h1>

        <p>
          Discover restaurants, explore dishes and order with AI.
        </p>

        <div className="search-row">
          <input
            value={city}
            onChange={(e) => setCity(e.target.value)}
            placeholder="Enter city"
          />

          <button
            onClick={loadRestaurants}
            disabled={loading}
          >
            Find Restaurants
          </button>

          <button
            onClick={() => loadDishes()}
            disabled={loading}
          >
            Explore Dishes
          </button>
        </div>
      </section>

      {/* Loading and Error */}
      {loading && (
        <p className="notice">Loading, please wait...</p>
      )}

      {error && (
        <p className="notice" role="alert">
          {error}
        </p>
      )}

      {/* Restaurants */}
      <section className="section">
        <h2>🏪 Restaurants</h2>

        {restaurants.length === 0 && (
          <p>Click Find Restaurants to see restaurants.</p>
        )}

        <div className="cards">
          {restaurants.map((restaurant) => (
            <div className="card" key={restaurant.id}>
              <h3>{restaurant.name}</h3>

              <p>
                {restaurant.cuisine || "Restaurant"}
              </p>

              <p>
                ⭐ {restaurant.rating ?? "N/A"}
              </p>

              <button
                onClick={() => loadDishes(restaurant.id)}
                disabled={loading}
              >
                View Dishes
              </button>
            </div>
          ))}
        </div>
      </section>

      {/* Available Dishes */}
      <section className="section" id="available-dishes">
        <h2>
          🍕 Available Dishes
          {selectedRestaurant
            ? ` - ${selectedRestaurant}`
            : ""}
        </h2>

        {dishes.length === 0 && (
          <p>
            Click Explore Dishes or View Dishes to see food items.
          </p>
        )}

        <div className="cards">
          {dishes.map((dish) => (
            <div className="card" key={dish.id}>
              <h3>{dish.name}</h3>

              <p>💰 ₹{dish.price}</p>

              <p>{dish.veg_type}</p>

              <p>⭐ {dish.rating}</p>

              <p>
                Jain Friendly:{" "}
                {dish.jain_friendly ? "Yes" : "No"}
              </p>

              <button
                onClick={() => addToCart(dish)}
              >
                Add to Cart
              </button>
            </div>
          ))}
        </div>
      </section>

      {/* AI Assistant */}
      <section className="section">
        <h2>🤖 AI Food Assistant</h2>

        <div className="assistant">
          <input
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") askAssistant();
            }}
            placeholder="Example: I want Jain food under 200"
          />

          <button
            onClick={askAssistant}
            disabled={loading}
          >
            Ask AI
          </button>
        </div>

        {answer && (
          <div>
            <p>
              {answer.message || answer.response || ""}
            </p>

            <div className="cards">
              {(answer.recommendations || []).map(
                (dish, index) => (
                  <div className="card" key={dish.dish_id || index}>
                    <h3>{dish.dish_name}</h3>

                    <p>💰 ₹{dish.price}</p>

                    <p>⭐ {dish.rating}</p>

                    <p>🍽️ {dish.veg_type}</p>

                    <p>🏪 {dish.restaurant_name}</p>

                    <p>
                      Restaurant Rating: ⭐{" "}
                      {dish.restaurant_rating}
                    </p>

                    <p>
                      Jain Friendly:{" "}
                      {dish.jain_friendly ? "Yes" : "No"}
                    </p>
                  </div>
                )
              )}
            </div>
          </div>
        )}
      </section>

      {/* Cart */}
      <section className="section">
        <h2>🛒 Your Cart ({cart.length} items)</h2>

        {cart.length === 0 && (
          <p>Your cart is empty.</p>
        )}

        {cart.map((item) => (
          <div className="cart-item" key={item.dish_id}>
            <p>
              {item.name} × {item.quantity}
              {" — "}₹{item.price * item.quantity}
            </p>

            <button
              onClick={() => removeFromCart(item.dish_id)}
            >
              Remove
            </button>
          </div>
        ))}

        {cart.length > 0 && (
          <>
            <h3>Cart Total: ₹{cartTotal}</h3>

            <button
              onClick={previewOrder}
              disabled={loading}
            >
              Preview Order
            </button>
          </>
        )}

        {preview && (
          <div className="result">
            <h3>Order Preview</h3>

            <p>Total: ₹{preview.total}</p>

            <p>Payment: Not paid</p>

            <button
              onClick={confirmOrder}
              disabled={loading}
            >
              Confirm Demo Order
            </button>
          </div>
        )}

        {order && (
          <div className="result">
            <h3>Order Successful! 🎉</h3>

            <p>Order ID: {order.order_id}</p>

            <p>Total: ₹{order.total}</p>

            <p>Status: {order.status}</p>

            <p>Payment: {order.payment_status}</p>
            <button onClick={trackOrder} disabled={loading}>
  Track My Order
  <button
  onClick={cancelOrder}
  disabled={loading || order.status === "Cancelled"}
>
  Cancel Order
</button>
</button>

{tracking && (
  <div>
    <h3>Order Tracking</h3>
    <p>Status: {tracking.status}</p>
   <p>
  ETA: {tracking.estimated_delivery_minutes ?? "N/A"} minutes
</p>
  </div>
)}
          </div>
        )}
      </section>

      {/* Footer */}
      <footer>
        © 2026 Twiggy Genie | AI Food Ordering System
      </footer>

    </div>
  );
}

export default App;
