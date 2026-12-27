# Twiggy Genie – AI Food Ordering System

AI-powered food ordering application built for India AI Open Round 2.

## Features
- User registration and login
- JWT authentication
- Restaurant search by city
- Browse restaurant menus and dishes
- Add and remove dishes from cart
- Food Assistant with natural-language preference filtering
- Order preview and confirmation
- Order tracking and cancellation
- MCP server with 8 registered tools
- 26 automated API evaluation tests (26 passed)

## Technology Stack
- Frontend: React, JavaScript, CSS
- Backend: Python, FastAPI
- Database: SQLite
- Data Storage: JSON
- MCP: Python MCP SDK
- HTTP Client: HTTPX
- Testing: Pytest
- Deployment: Vercel

## Project Structure
- `backend/` – API, authentication and MCP server
- `frontend/` – React application
- `dataset/` – Restaurant and dish datasets
- `docs/` – Project documentation
- `backend/tests/` – Automated API tests

## Run Locally

### 1. Backend Setup

Create and activate a virtual environment, then install dependencies:

```bash
pip install -r backend/requirements.txt
```

Set the required environment variables in PowerShell:

```powershell
$env:PYTHONPATH = "backend"
$env:TWIGGY_SECRET_KEY = "your_test_secret_key"
```

Start the backend:

```powershell
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8001
```

Backend API documentation:

`http://127.0.0.1:8001/docs`

### 2. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL shown by Vite.

## Run Automated Tests

From the project root:

```powershell
$env:PYTHONPATH = "backend"
$env:TWIGGY_SECRET_KEY = "your_test_secret_key"
python -m pytest backend/tests/test_api.py -v
```

Latest test result:
- Total tests: 26
- Passed: 26
- Failed: 0

## MCP Tools

The MCP server registers these eight tools:

1. `search_restaurants`
2. `get_menu`
3. `add_to_cart`
4. `view_cart`
5. `preview_order`
6. `place_order`
7. `track_order`
8. `cancel_order`

AI Agent tool-calling integration is still pending.

## Deployment

- Frontend: https://twiggy-genie-five-psi.vercel.app
- Backend: https://twiggy-genie-83sg.vercel.app
- API Documentation: https://twiggy-genie-83sg.vercel.app/docs

## Project Documentation
- `ARCHITECTURE.md` – System architecture
- `FEATURE_STATUS.md` – Milestone status
- `TEST_LOG.md` – Testing results
- `AI_USAGE.md` – AI usage details
- `.env.example` – Environment variable template

## Project Status

The frontend and backend are deployed and tested. All 26 automated API tests passed. MCP tools are registered. AI Agent integration and complete guardrail evaluation remain pending.