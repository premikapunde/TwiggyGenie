# Twiggy Genie – System Architecture

## 1. Project Overview
Twiggy Genie is an AI-powered food ordering application designed for users in India. It helps users discover restaurants, explore menus, manage orders, and track deliveries.

## 2. Technology Stack
- Frontend: React.js
- Backend: Python, FastAPI
- Database: SQLite
- Data Storage: JSON datasets
- MCP Server: Model Context Protocol
- Deployment: Vercel

## 3. System Components

### Frontend
The React frontend provides user registration, login, restaurant search, menu browsing, cart management, order placement, tracking, and cancellation.

### Backend
The FastAPI backend provides REST APIs for authentication, restaurants, dishes, cart operations, and order management.

### Database
SQLite stores order and cart information. Restaurant and dish information is loaded from JSON datasets.

### MCP Server
The MCP server exposes eight tools:
1. search_restaurants
2. get_menu
3. add_to_cart
4. view_cart
5. preview_order
6. place_order
7. track_order
8. cancel_order

## 4. Application Flow
1. User opens the React application.
2. User registers or logs in.
3. Frontend communicates with the FastAPI backend.
4. Backend loads restaurant and dish information.
5. User selects dishes and manages the cart.
6. User previews and confirms an order.
7. User can track or cancel an eligible order.

## 5. Deployment
The frontend and backend are deployed using Vercel.

## 6. Current Implementation Status
The live frontend and backend have been tested for registration, login, restaurant search, menu browsing, cart operations, order preview, order confirmation, tracking, and cancellation.

The MCP server has been started successfully and all eight required tools have been registered. Individual tool testing is still in progress.

The automated API evaluation suite contains 26 test cases. All 26 tests passed with zero failures using Pytest.

The AI Agent tool-calling integration and complete guardrail evaluation are still pending.

## 7. System Architecture Diagram

```mermaid
flowchart TD
    A[User] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[Authentication and JWT]
    C --> E[Restaurant and Dish JSON Data]
    C --> F[SQLite Database]
    B --> G[MCP Client]
    G --> H[MCP Server]
    H --> C
    C --> I[Order Management]
    I --> F
```

## 8. Database Data Model

### Users
- Stores registered user and authentication information.
- User authentication is handled by the authentication module.

### Carts
- user_id – Identifies the cart owner.
- items – Stores cart items and quantities in JSON format.
- updated_at – Stores the last cart update time.

### Orders
- id – Unique order identifier.
- user_id – Identifies the user who placed the order.
- restaurant_id – Identifies the selected restaurant.
- items – Stores ordered dishes in JSON format.
- total – Stores the order amount.
- status – Stores the current order status.
- created_at – Stores the order creation time.

### Restaurant and Dish Data
- Restaurant and dish information is stored in JSON datasets.
- These datasets are loaded by the FastAPI backend.

## 9. Technology Trade-offs

### React.js
- Advantage: Reusable components and interactive user interface.
- Trade-off: Requires a separate backend API for data operations.

### FastAPI
- Advantage: Lightweight, fast API development and automatic API documentation.
- Trade-off: Requires proper authentication, validation, and error handling.

### SQLite
- Advantage: Simple setup and no separate database server required.
- Trade-off: Not ideal for high-concurrency production workloads.

### JSON Datasets
- Advantage: Easy to maintain and load restaurant and dish information.
- Trade-off: Not suitable for frequent real-time updates or large-scale data management.

### MCP
- Advantage: Provides a standardized way to expose application functions as tools.
- Trade-off: Requires an AI agent integration to enable autonomous tool calling.

### Vercel
- Advantage: Convenient deployment for web applications and serverless APIs.
- Trade-off: Serverless storage and execution constraints require additional planning for persistent data.