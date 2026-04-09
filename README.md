# Market Analyzer

Marketing intelligence platform powered by [MiroFish](https://github.com/666ghj/MiroFish) multi-agent simulation.

Simulate thousands of autonomous consumer agents to predict campaign performance, market sentiment, and competitive dynamics — before spending real budget.

## Features

- **Campaign Simulator** — Input campaign parameters, simulate consumer reactions, get engagement metrics and sentiment analysis
- **Sentiment Analyzer** — Predict how diverse consumer segments feel about your brand with agent interviews
- **Competitor War Room** — Simulate competitive market dynamics, estimate market share, find optimal counter-strategies
- **Report Center** — View AI-generated reports and chat with the report agent for follow-up insights

## Architecture

```
React Dashboard (5173) → FastAPI Middleware (8000) → MiroFish Backend (5001)
```

- **Dashboard**: React 18 + TypeScript + Vite + Tailwind CSS + Recharts
- **Middleware**: FastAPI + SQLAlchemy + httpx (translates marketing concepts into MiroFish API calls)
- **MiroFish**: Unmodified upstream — multi-agent simulation engine with LLM-powered agents

## Quick Start

### Prerequisites

- Docker and Docker Compose
- An OpenAI-compatible LLM API key
- A [Zep Cloud](https://www.getzep.com/) API key (for agent memory)

### Setup

```bash
# 1. Clone and configure
cp .env.example .env
# Edit .env with your API keys

# 2. Launch everything
docker compose up -d

# 3. Open the dashboard
open http://localhost:5173
```

### Local Development (without Docker)

```bash
# Backend middleware
cd middleware
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Frontend dashboard
cd dashboard
npm install
npm run dev
```

## Testing

```bash
# Unit tests (no external dependencies)
python -m pytest tests/unit/ -v

# Integration tests (requires running MiroFish)
python -m pytest tests/integration/ -m integration -v

# Smoke test (requires full stack)
python -m pytest tests/smoke/ -v
```

## Environment Variables

| Variable | Description |
|---|---|
| `LLM_API_KEY` | OpenAI-compatible API key |
| `LLM_BASE_URL` | LLM API base URL |
| `LLM_MODEL_NAME` | Model name (e.g. `gpt-4o-mini`) |
| `ZEP_API_KEY` | Zep Cloud API key for agent memory |
| `MIROFISH_API_URL` | MiroFish backend URL (default: `http://mirofish:5001`) |

## API Endpoints

| Endpoint | Description |
|---|---|
| `GET /api/health` | System health check |
| `POST /api/campaigns` | Create and run a campaign simulation |
| `GET /api/campaigns/{id}/status` | Poll simulation progress |
| `GET /api/campaigns/{id}/results` | Get simulation results |
| `POST /api/sentiment` | Create sentiment analysis |
| `POST /api/competitors` | Create competitor analysis |
| `GET /api/reports` | List all reports |
| `POST /api/reports/{id}/chat` | Chat with report agent |
