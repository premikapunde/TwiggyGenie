# Twiggy Genie – AI Food Ordering System

AI-powered food ordering application built for India AI Open Round 2.

## Features
- User registration and login
- Restaurant search by city
- Browse restaurant menus
- Add and remove dishes from cart
- AI Food Assistant
- Order preview and confirmation
- Order tracking and cancellation
- MCP server with 8 tools

## Technology Stack
- Frontend: React, JavaScript, CSS
- Backend: Python, FastAPI
- Database: SQLite
- MCP: Python MCP SDK
- HTTP Client: HTTPX

## Project Structure
- backend/ – API and MCP server
- frontend/ – React application
- dataset/ – Restaurant and dish datasets
- docs/ – Project documentation

## Run Locally

### Backend
```bash
python -m uvicorn backend.main:app --reload --port 8001

## Frontend

The frontend is developed using React and Vite.

To start the frontend:

```bash
cd frontend
npm install
npm run dev