# Universal AI Growth Platform

A free, locally runnable growth-operations demo. Give it a business URL and an objective and it
produces cited research, a campaign strategy, three copy variants, three visuals, an approval step,
scored leads, a dashboard, and an audit trail. A roster of specialist agents, including a
Grok-style finance agent, answers questions from the same workspace data.

Everything runs on one machine with no paid services. Fixtures, fallbacks, and synthetic metrics are
labelled in the API and the UI.

## What works

- Multi-tenant org -> workspace -> brand model with JWT auth and role checks.
- Live research fetch with traceable sources, plus a labelled fallback when a site is unreachable.
- Campaign strategy, copy variants, and image concepts from a free/demo provider.
- Human approval or rejection before a campaign is treated as approved.
- Synthetic campaign metrics seeded on approval, clearly marked as simulated.
- CSV lead import, manual lead capture, duplicate detection, explainable 0-100 scoring, stage moves,
  and manual score overrides with feedback.
- Dashboard KPIs, campaign totals, lead stages, and score distribution.
- Built-in Competitor Analyst, Growth CFO, and Creative Director agents; custom agents with a
  system prompt and tool allow-list.
- Activity feed combining approvals and workflow events.

## Stack

- Backend: Python 3.12, FastAPI, SQLAlchemy, SQLite, scikit-learn, pytest.
- Frontend: Node 24, React 18, TypeScript, Vite, Recharts.
- Optional models: local Ollama or any OpenAI-compatible endpoint. The default demo provider needs
  no model server and no API key.

## Prerequisites

- Python 3.12
- Node.js 24 (Node 20+ should work; `npm.cmd` is used on Windows because `npm.ps1` may be blocked)
- Optional: Ollama for local generation
- No Docker, Postgres, Redis, or paid API account is required

## Quick start

### 1. Backend

From the repository root:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m app.seed --reset
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

The API is at `http://127.0.0.1:8000`. Health check: `GET /api/health`.

On macOS/Linux use `python3 -m venv .venv`, `source .venv/bin/activate`, and
`.venv/bin/python -m uvicorn app.main:app --port 8000`.

### 2. Frontend

In a second terminal:

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open `http://localhost:5173`. Vite proxies `/api` and `/media` to the backend on port 8000.

### 3. Demo credentials

```text
Email:    demo@svc.local
Password: demo1234
```

The seed creates:

- Organization: Northstar Agency
- Workspace: Growth Lab
- Brand: Stripe (`https://stripe.com`)
- One approved campaign, six creatives, fourteen days of synthetic metrics, six scored leads, and
  three built-in agents.

Reset at any time:

```powershell
cd backend
.\.venv\Scripts\python.exe -m app.seed --reset
```

## Provider configuration

Copy `backend/.env.example` to `backend/.env` and edit it. The default is fully offline for text:

```env
LLM_PROVIDER=demo
```

Demo mode uses deterministic local fixtures. It is fast, free, and labelled simulated. If a remote
provider fails, the app falls back to these fixtures.

### Local Ollama

```powershell
ollama pull qwen2.5vl:3b
$env:LLM_PROVIDER = "ollama"
ollama serve
```

Relevant settings:

```env
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5vl:3b
```

### Any OpenAI-compatible endpoint

Use a free or self-hosted endpoint that implements `/chat/completions`:

```env
LLM_PROVIDER=openai
OPENAI_BASE_URL=http://localhost:11434/v1
OPENAI_API_KEY=optional
OPENAI_MODEL=your-model
```

If no base URL is configured, the app stays on the demo provider. Responses that fail schema
validation also fall back to the demo fixtures.

### Images

`IMAGE_PROVIDER=auto` tries free Pollinations text-to-image and falls back to a locally generated
SVG listed in the campaign. Every fallback is marked simulated. No paid image API is used.

## Tests and checks

Backend suite, from `backend`:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Frontend typecheck and production build, from `frontend`:

```powershell
npm.cmd run build
```

The acceptance walkthrough is in [`demo.md`](demo.md).

## API overview

All routes except login, signup, and health require `Authorization: Bearer <token>`.

- `POST /api/auth/login`, `GET /api/auth/me`
- `POST /api/orgs`, `GET/POST /api/workspaces`
- `GET/POST /api/brands`, `GET /api/brands/{id}`
- `POST /api/tasks`, `GET /api/tasks`, `GET /api/tasks/{id}`, `POST /api/tasks/{id}/cancel`
- `GET /api/campaigns`, `GET /api/campaigns/{id}`
- `POST /api/campaigns/{id}/approve`, `POST /api/campaigns/{id}/reject`
- `GET/POST /api/leads`, `GET/PATCH /api/leads/{id}`,
  `POST /api/brands/{id}/leads/import`
- `GET /api/brands/{id}/dashboard`
- `GET/POST /api/agents`, `PATCH/DELETE /api/agents/{id}`,
  `POST /api/agents/{id}/chat`, `GET /api/agents/{id}/conversations`
- `POST /api/supervisor/message`
- `GET /api/activity`
- `GET /api/health`

Tenant IDs are always scoped to the logged-in organization. Cross-tenant access returns 404.

## Simulated versus real

The UI shows a `Simulated data` badge in the sidebar and contextual badges on campaigns,
creatives, metrics, agent replies, and activity events.

- Research uses a live HTTP fetch when possible. If the page is unreachable, a labelled fixture is
  used.
- Text generation defaults to local fixtures. Ollama/OpenAI-compatible output is real model output,
  but campaign business claims still need human review.
- Images may come from Pollinations or a local SVG fallback. Providers are shown per creative.
- Metrics after approval are synthetic and labelled. There is no ad-platform publishing.
- Lead scores are a deterministic local model with visible reasons, not a model trained on real
  conversion data.
- Agent finance answers use workspace campaign metrics and state assumptions; they do not invent
  revenue attribution.

## Free-only scope and Higgsfield note

This build deliberately uses no paid integrations. Higgsfield is not included: its MCP access
requires a paid subscription and its API requires prepaid USD credits. The image pipeline therefore
uses free Pollinations plus a local SVG fallback.

Deferred from the broader product spec: real Meta/LinkedIn publishing, social scheduling, video,
voice, meeting intelligence, and revenue attribution.

## Project layout

```text
backend/
  app/
    api/            FastAPI routers
    services/       research, strategy, creative, workflow, scoring, agents, metrics
    services/llm/   demo, Ollama, OpenAI-compatible providers and fallbacks
    models.py       SQLAlchemy models
    seed.py         demo reset and seed data
  tests/            pytest suite and fixtures
frontend/
  src/
    pages/          Command Center, Campaign, Leads, Dashboard, Agents, Activity, Login
    components/     layout, timeline, score bar, chat drawer, source list, badges
    api.ts          fetch wrapper with bearer token
docs/
  superpowers/plans/ implementation plan
```

## Troubleshooting

- `npm.ps1 cannot be loaded`: use `npm.cmd`.
- `401` after reset: sign in again; the seeded user ID is stable but tokens expire.
- Research falls back to fixtures: the target site blocked the request or timed out. The campaign
  still works and the fallback is labelled.
- Images are SVGs: Pollinations was unavailable or slow; this is expected and free.
- Port already in use: stop the old process or run uvicorn/vite with a different port.
- Database state looks stale: run `python -m app.seed --reset` from `backend`.
