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