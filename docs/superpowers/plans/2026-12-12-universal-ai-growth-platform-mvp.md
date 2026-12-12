# Universal AI Growth Platform — 24-Hour Demo Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship a locally runnable, completely free demo of PRD §12: a marketing-agency workspace that turns a business URL and objective into cited research, a campaign strategy, three copy + three image creatives, an approve/reject gate, a persisted campaign, scored leads, and a dashboard — plus user-created Grok-style specialist agents, including a finance/ROI "Growth CFO", with every simulated external action labelled.

**Architecture:** A FastAPI + SQLite monolith with a `WorkflowRunner` pipeline (LangGraph `StateGraph` when importable; sequential fallback with the same interface), an LLM adapter chain (`demo` fixtures → optional Ollama → optional free OpenAI-compatible endpoint), in-process background tasks, local media files, and a React/Vite/TypeScript SPA. No Docker, Redis, Celery, pgvector, S3, paid APIs, or local image model.

**Tech Stack:** Python 3.12, FastAPI, SQLAlchemy 2, Pydantic v2, LangGraph, scikit-learn, httpx, BeautifulSoup, PyJWT, pytest; React 18, TypeScript, Vite, React Router, Recharts; SQLite; Pollinations (free, hosted, keyless) images with local SVG fallback; Ollama (free, local) optional.

**Spec:** `prd.md`. Amendments recorded here: free-only providers (Higgsfield excluded because its MCP requires an active paid subscription and its API requires a prepaid USD balance), SQLite/in-process infrastructure instead of Docker services, and "Grok for finance" treated as a reference for a seeded finance/ROI specialist agent inside the marketing platform — not a product pivot.

---

## Global Constraints

- **Completely free.** No paid API keys, no paid subscriptions, no prepaid balances. Higgsfield is explicitly excluded. Default is `LLM_PROVIDER=demo`; Ollama and free OpenAI-compatible keys are optional.
- **No local image-generation model.** Images come from Pollinations (hosted, free, keyless) with an automatic local SVG poster fallback.
- **No Docker.** SQLite database, local `media/` directory, FastAPI `BackgroundTasks`, single process. Do not add Redis, Celery, Postgres, pgvector, or S3.
- **Windows commands.** Use `C:\Users\Asus\Desktop\SVC` as the repo root. Use `npm.cmd`, never `npm.ps1` (PowerShell execution policy blocks it). Use `.venv\Scripts\python.exe` directly; do not rely on activation.
- **Git isolation.** `SVC` sits inside the home-directory git repo. Run `git init` in `SVC` and run every `git` command with `SVC` as the working directory. Never stage files outside `SVC`.
- **Simulated data must be labelled.** Every fixture, fallback, and synthetic metric carries `simulated: true` or `is_simulated: true`; the UI shows a "Simulated" badge. Real fetched pages and Pollinations images are not labelled simulated.
- **Tenant isolation.** Every query is scoped by the JWT's `org_id` (and `workspace_id` where relevant). Cross-tenant access returns `404`, not `403`, to avoid leaking existence.
- **Timebox.** 24 hours. If a step threatens the demo, cut in this order: SSE streaming → Pollinations (SVG only) → custom-agent editing (creation + chat stay) → dashboard chart polish. Never cut approval, citations, scoring reasons, or simulated labels.
- **Deferred per PRD §11 "Next release":** real Meta/LinkedIn publishing and metrics sync, social scheduling, video generation, voice qualification, meeting intelligence, and campaign-to-revenue attribution. They are not built; anything shown in their place must be labelled simulated.
- **Frontend test cycle.** Backend uses TDD with pytest. Frontend tasks use `npm.cmd run build` (TypeScript + Vite) as the gate plus the manual acceptance steps listed in the task.
- **Secrets.** `.env` is git-ignored; only `.env.example` is committed. The demo credentials are deliberately public.

---

## Review Focus

1. **Unreachable or invalid business URL** — research must still complete using a clearly labelled fixture, never 500 or hang. Test in Task 5: `test_research_fetch_failure_falls_back`.
2. **LLM returns invalid JSON or Ollama is down** — structured steps and agent chat must fall back to deterministic fixtures with a `simulated` marker. Test in Task 4: `test_fallback_provider_uses_demo_on_invalid_json`; chat fallback in Task 10.
3. **Cross-tenant identifiers** — requesting another organization's brand, campaign, lead, or agent by ID must return 404. Tests in Tasks 2, 7, 8, and 10.
4. **Lead duplicates and malformed CSV** — email matching is case-insensitive and whitespace-trimmed; duplicates are skipped, bad rows reported per row, and manual duplicates return 409. Tests in Task 8.
5. **Image provider timeout** — a Pollinations failure must still produce a local SVG file and complete the pipeline. Test in Task 6: `test_image_provider_falls_back_to_svg`.

Also pinned by tests: approval transitions are one-way (`draft → approved|rejected`, conflicts return 409, Task 7) and scores are always 0–100 with at least one reason (Task 8).

---

## File Structure

```
SVC/
  .gitignore
  README.md                     # run instructions + demo script link
  demo.md                       # live demo checklist
  docs/superpowers/plans/       # this plan
  backend/
    requirements.txt
    .env.example
    .venv/                      # ignored
    svc.db                      # ignored
    media/                      # ignored; local images
    app/
      __init__.py
      main.py                   # FastAPI app, CORS, static media, router
      config.py                 # Settings + get_settings()
      db.py                     # Base, engine, SessionLocal, get_db, init_db
      models.py                 # all SQLAlchemy models (single file for speed)
      schemas.py                # API Pydantic models
      security.py               # PBKDF2 hashing, JWT create/decode
      deps.py                   # get_current_user, require_role, brand scope
      seed.py                   # idempotent demo seed
      api/
        __init__.py
        router.py               # includes all routers
        auth.py
        orgs.py
        brands.py
        tasks.py
        campaigns.py
        leads.py
        dashboard.py
        agents.py
        activity.py
      services/
        __init__.py
        llm/
          __init__.py
          base.py               # LLMProvider protocol, FallbackProvider
          schemas.py            # ResearchOutput, StrategyOutput, CopyOutput
          fixtures.py           # deterministic demo content
          prompts.py
          demo.py
          ollama.py
          openai_compat.py
          factory.py            # get_llm(), llm_health()
        research.py             # fetch_page + research run
        strategy.py
        creative.py
        images.py               # Pollinations + SVG fallback
        workflow.py             # WorkflowRunner (research→strategy→creative→campaign)
        supervisor.py           # @mention routing
        agent_chat.py           # Grok-style agent conversations
        scoring.py              # LogisticRegression + reason codes
        leads.py                # CSV import, dedupe
        metrics.py              # simulated metrics seeding + aggregates
        audit.py
    tests/
      conftest.py
      test_health.py
      test_auth.py
      test_tenancy.py
      test_seed.py
      test_llm.py
      test_research.py
      test_workflow.py
      test_images.py
      test_approval.py
      test_scoring.py
      test_leads.py
      test_dashboard.py
      test_agents.py
      fixtures/leads.csv
  frontend/
    package.json
    vite.config.ts
    tsconfig.json
    index.html
    src/
      main.tsx
      App.tsx
      api.ts
      types.ts
      auth.tsx
      styles.css
      components/
        Layout.tsx
        Badge.tsx
        TaskTimeline.tsx
        SourceList.tsx
        ScoreBar.tsx
        KpiCard.tsx
        AgentChatDrawer.tsx
      pages/
        Login.tsx
        CommandCenter.tsx
        Campaign.tsx
        Leads.tsx
        Dashboard.tsx
        Agents.tsx
        Activity.tsx
```

**Responsibilities.** `models.py` is the only schema definition; `services/*` contain domain logic and never touch HTTP; `api/*` validate/scope/persist and delegate; `llm/*` isolate all provider-specific behavior; `workflow.py` exposes the single `WorkflowRunner.run(task_id)` entry point that later tasks extend; the frontend talks only through `src/api.ts`.

---

## Tasks

### Task 1: Bootstrap repo, backend skeleton, health check

**Files:**
- Create: `.gitignore`, `backend/requirements.txt`, `backend/.env.example`
- Create: `backend/app/__init__.py`, `backend/app/config.py`, `backend/app/db.py`, `backend/app/main.py`
- Create: `backend/tests/conftest.py`, `backend/tests/test_health.py`

**Interfaces:**
- Consumes: nothing.
- Produces: `app.config.Settings` / `get_settings()` with `database_url`, `jwt_secret`, `jwt_algorithm`, `llm_provider`, `ollama_base_url`, `ollama_model`, `openai_base_url`, `openai_api_key`, `openai_model`, `image_provider`, `media_dir`; `app.db.Base`, `engine`, `SessionLocal`, `get_db()`, `init_db()`; `app.main.app`; `GET /api/health → {"status": "ok", "llm_provider": str}`.

- [ ] **Step 1: Initialise the isolated repo and ignore files**

Run from `C:\Users\Asus\Desktop\SVC`:

```powershell
git init
@"
.venv/
__pycache__/
*.pyc
.pytest_cache/
*.db
.env
media/
test_media/
node_modules/
dist/
frontend/.vite/
"@ | Set-Content -Encoding utf8 .gitignore
```

- [ ] **Step 2: Create dependencies and environment template**

`backend/requirements.txt`:

```text
fastapi>=0.115
uvicorn[standard]>=0.30
sqlalchemy>=2.0
pydantic>=2.7
pydantic-settings>=2.3
PyJWT>=2.8
python-multipart>=0.0.9
httpx>=0.27
beautifulsoup4>=4.12
scikit-learn>=1.4
numpy>=1.26
langgraph>=0.2
pytest>=8
```

`backend/.env.example`:

```text
DATABASE_URL=sqlite:///./svc.db
JWT_SECRET=dev-secret-change-me
LLM_PROVIDER=demo
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5vl:3b
OPENAI_BASE_URL=
OPENAI_API_KEY=
OPENAI_MODEL=
IMAGE_PROVIDER=auto
MEDIA_DIR=media
```

Run:

```powershell
python -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

- [ ] **Step 3: Write the failing health test**

`backend/tests/conftest.py` must set the test environment **before** importing the app:

```python
import os, shutil
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_svc.db"
os.environ["LLM_PROVIDER"] = "demo"
os.environ["IMAGE_PROVIDER"] = "svg"
os.environ["MEDIA_DIR"] = "test_media"

import pytest
from fastapi.testclient import TestClient
from app.db import Base, SessionLocal, engine
from app.main import app


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    shutil.rmtree(Path("test_media"), ignore_errors=True)
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
```

`backend/tests/test_health.py`:

```python
def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
```

- [ ] **Step 4: Run the test and verify it fails**

Run from `backend`:

```powershell
.venv\Scripts\python.exe -m pytest tests/test_health.py -q
```

Expected: collection error because `app.db` / `app.main` do not exist.

- [ ] **Step 5: Implement config, database, app**

`config.py`: `Settings(BaseSettings)` with the fields above and `model_config = SettingsConfigDict(env_file=".env", extra="ignore")`; `@lru_cache get_settings()`.

`db.py`: create `engine = create_engine(settings.database_url, connect_args={"check_same_thread": False})`, `SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)`, `class Base(DeclarativeBase)`, `get_db()` generator, `init_db()` calling `Base.metadata.create_all(bind=engine)`.

`main.py`: `app = FastAPI(title="Universal AI Growth Platform")`, add `CORSMiddleware` allowing `http://localhost:5173` and `http://127.0.0.1:5173`, create `settings.media_dir` with `mkdir(parents=True, exist_ok=True)`, mount it at `/media` with `StaticFiles(..., check_dir=False)`, call `init_db()` on startup, and define `GET /api/health`.

- [ ] **Step 6: Run the test and verify it passes**

```powershell
.venv\Scripts\python.exe -m pytest tests/test_health.py -q
```

Expected: `1 passed`.

- [ ] **Step 7: Smoke-run the server**

```powershell
.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

Open `http://127.0.0.1:8000/api/health`, expect `{"status":"ok","llm_provider":"demo"}`. Stop with `Ctrl+C`.

- [ ] **Step 8: Commit**

From `SVC`:

```powershell
git add .gitignore backend
git commit -m "chore: bootstrap FastAPI backend and health check"
```

---

### Task 2: Accounts, authentication, tenancy, brands

**Files:**
- Create: `backend/app/models.py` (account tables only for this task), `backend/app/schemas.py`, `backend/app/security.py`, `backend/app/deps.py`
- Create: `backend/app/api/__init__.py`, `backend/app/api/router.py`, `backend/app/api/auth.py`, `backend/app/api/orgs.py`, `backend/app/api/brands.py`
- Modify: `backend/app/main.py` (include router)
- Create: `backend/tests/test_auth.py`, `backend/tests/test_tenancy.py`

**Interfaces:**
- Consumes: `Settings`, `Base`, `get_db`.
- Produces:
  - Models: `Organization(id, name, created_at)`, `Workspace(id, org_id, name, created_at)`, `Brand(id, workspace_id, name, website_url, industry, brand_voice, positioning, created_at)`, `User(id, org_id, workspace_id, email, password_hash, role, created_at)`.
  - `hash_password(str) -> str`, `verify_password(str, str) -> bool`, `create_access_token(user) -> str`, `decode_token(str) -> dict` (claims: `sub`, `org_id`, `workspace_id`, `role`).
  - `get_current_user(...) -> User`, `require_role(*roles)`.
  - Endpoints:
    - `POST /api/orgs {name, email, password, workspace_name}` → `{org, workspace, user, access_token}`
    - `POST /api/auth/login {email, password}` → `{access_token, user}`
    - `GET /api/auth/me` → user
    - `GET /api/workspaces` / `POST /api/workspaces {name}`
    - `GET /api/brands` / `POST /api/brands {workspace_id, name, website_url, industry, brand_voice, positioning?}` / `GET /api/brands/{id}`

- [ ] **Step 1: Write failing auth and tenancy tests**

`test_auth.py`:

```python
def test_org_signup_returns_token_default_workspace_and_owner(client):
    r = client.post("/api/orgs", json={
        "name": "Acme Agency", "email": "owner@acme.test",
        "password": "secret123", "workspace_name": "Growth Lab",
    })
    assert r.status_code == 201
    body = r.json()
    assert body["workspace"]["name"] == "Growth Lab"
    assert body["user"]["role"] == "owner"
    assert body["access_token"]

def test_login_and_me(client):
    client.post("/api/orgs", json={
        "name": "Acme", "email": "a@b.test", "password": "secret123",
        "workspace_name": "W",
    })
    token = client.post("/api/auth/login", json={
        "email": "a@b.test", "password": "secret123",
    }).json()["access_token"]
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200 and me.json()["email"] == "a@b.test"
```

`test_tenancy.py`:

```python
def _signup(client, name, email):
    r = client.post("/api/orgs", json={
        "name": name, "email": email, "password": "secret123",
        "workspace_name": "W",
    })
    body = r.json()
    return body["access_token"], body["workspace"]["id"]

def test_second_org_cannot_read_first_brand(client):
    token_a, ws_a = _signup(client, "A", "a@a.test")
    token_b, _ = _signup(client, "B", "b@b.test")
    brand = client.post("/api/brands", headers={"Authorization": f"Bearer {token_a}"}, json={
        "workspace_id": ws_a, "name": "Client A", "website_url": "https://stripe.com",
        "industry": "Fintech", "brand_voice": "Direct",
    }).json()
    r = client.get(f"/api/brands/{brand['id']}", headers={"Authorization": f"Bearer {token_b}"})
    assert r.status_code == 404

def test_viewer_cannot_create_brand(client, db):
    from app.models import User
    from app.security import hash_password
    token, ws_id = _signup(client, "A", "owner@a.test")
    owner = db.query(User).filter_by(email="owner@a.test").one()
    db.add(User(org_id=owner.org_id, workspace_id=ws_id, email="viewer@a.test",
                password_hash=hash_password("secret123"), role="viewer"))
    db.commit()
    viewer_token = client.post("/api/auth/login", json={
        "email": "viewer@a.test", "password": "secret123",
    }).json()["access_token"]
    r = client.post("/api/brands", headers={"Authorization": f"Bearer {viewer_token}"}, json={
        "workspace_id": ws_id, "name": "Nope", "website_url": "https://example.com",
        "industry": "Test", "brand_voice": "Neutral",
    })
    assert r.status_code == 403
```

- [ ] **Step 2: Run and verify failure**

```powershell
.venv\Scripts\python.exe -m pytest tests/test_auth.py tests/test_tenancy.py -q
```

Expected: failures for missing routes/models.

- [ ] **Step 3: Implement models, security, dependencies, routes**

Use PBKDF2-HMAC-SHA256 (120,000 iterations) with a random salt; store `pbkdf2$salt$digest`; verify with `hmac.compare_digest`. JWT via `jwt.encode`/`jwt.decode` with `HS256`. `get_current_user` reads `Authorization: Bearer`, decodes, loads the user, and 401s on any failure. `require_role("owner", "admin")` guards `POST /api/workspaces` and `POST /api/brands` (403 for viewers). Brand endpoints verify the workspace belongs to `user.org_id`; `GET /api/brands/{id}` returns 404 if the brand's org differs. Include all routers in `api/router.py`.

- [ ] **Step 4: Run tests and verify pass**

```powershell
.venv\Scripts\python.exe -m pytest tests/test_auth.py tests/test_tenancy.py -q
```

Expected: all pass.

- [ ] **Step 5: Commit**

```powershell
git add backend/app backend/tests
git commit -m "feat: auth, tenant-scoped orgs, workspaces, and brands"
```

---

### Task 3: All remaining tables, demo seed, built-in agents

**Files:**
- Modify: `backend/app/models.py` (all remaining tables)
- Create: `backend/app/services/__init__.py`, `backend/app/services/images.py` (SVG helper only in this task)
- Create: `backend/app/seed.py`
- Create: `backend/tests/test_seed.py`

**Interfaces:**
- Consumes: account models and helpers from Task 2.
- Produces models:
  - `Agent(id, org_id, workspace_id, name, slug, description, system_prompt, tools_json, output_kind, provider, model, is_builtin, is_enabled, created_at)`
  - `Conversation(id, org_id, workspace_id, agent_id, title, created_by, created_at)`
  - `Message(id, conversation_id, role, content, tool_calls_json, citations_json, created_at)`
  - `Task(id, org_id, workspace_id, brand_id, kind, status, objective, input_json, output_json, error, created_by, created_at, started_at, finished_at)`
  - `TaskEvent(id, task_id, seq, type, message, payload_json, created_at)`
  - `ResearchReport(id, task_id, brand_id, output_json, simulated, created_at)`
  - `Campaign(id, org_id, workspace_id, brand_id, research_id, name, objective, status, strategy_json, sources_json, simulated, created_at, approved_at, approved_by)`
  - `Creative(id, campaign_id, kind, variant_label, headline, body, cta, image_url, prompt, provider, is_simulated, created_at)`
  - `Approval(id, campaign_id, decision, comment, user_id, created_at)`
  - `Lead(id, org_id, workspace_id, brand_id, campaign_id, name, email, company, phone, source, stage, score, reasons_json, manual_override, feedback, created_at, updated_at)`
  - `Metric(id, campaign_id, date, impressions, clicks, spend_cents, leads, qualified_leads, meetings, conversions, revenue_cents, is_simulated, updated_at)`
  - `AuditLog(id, org_id, user_id, action, entity_type, entity_id, meta_json, created_at)`
- Produces `seed_demo(reset: bool = False) -> None`, `BUILTIN_AGENTS` list, and `make_svg(path, brand_name, headline, body, cta) -> Path`.
- Demo identity: org **Northstar Agency**, workspace **Growth Lab**, brand **Stripe** (`website_url=https://stripe.com`), user `demo@svc.local` / `demo1234`.
- Seeded agents: **Competitor Analyst**, **Growth CFO** (finance/ROI persona), **Creative Director**.

- [ ] **Step 1: Write the failing seed test**

```python
def test_seed_is_idempotent_and_creates_demo_data(client, db):
    from app.seed import seed_demo
    from app.models import Organization, Agent, Campaign, Creative, Lead, Metric
    seed_demo(reset=True)
    seed_demo(reset=False)
    assert db.query(Organization).count() == 1
    assert db.query(Agent).filter_by(is_builtin=True).count() == 3
    campaign = db.query(Campaign).filter_by(status="approved").one()
    assert db.query(Creative).filter_by(campaign_id=campaign.id).count() == 6
    assert db.query(Lead).filter_by(brand_id=campaign.brand_id).count() == 6
    assert db.query(Metric).filter_by(campaign_id=campaign.id).count() == 14
```

- [ ] **Step 2: Run and verify failure**

```powershell
.venv\Scripts\python.exe -m pytest tests/test_seed.py -q
```

Expected: import/model failures.

- [ ] **Step 3: Implement all models and the seed**

Create tables with `String` UUID primary keys (`uuid4().hex`), UTC timestamps, and `JSON` columns for structured payloads. `seed_demo(reset=True)` drops and recreates all tables, then inserts the demo org/workspace/brand/user, three agents, one approved campaign (`Q3 Billing Demand Gen`) with a 3-concept strategy, 3 copy creatives + 3 SVG image creatives under `media/seed/`, 14 days of deterministic metrics, and 6 leads with `lead1@example.com` … `lead6@example.com` (5 scored, 1 manual override) so they cannot collide with the CSV fixture. Use fixed values and `random.Random(42)` equivalents so reruns are stable. Skip insertion when the demo user already exists and `reset=False`.

Add these shared fixtures to `tests/conftest.py` (later tasks depend on them; list `auth` before `db` in test signatures so the seed reset happens first):

```python
@pytest.fixture()
def seeded(client):
    from app.seed import seed_demo
    from app.models import Brand, Campaign, Lead, Metric
    seed_demo(reset=True)
    token = client.post("/api/auth/login", json={
        "email": "demo@svc.local", "password": "demo1234",
    }).json()["access_token"]
    session = SessionLocal()
    brand = session.query(Brand).filter_by(name="Stripe").one()
    campaign = session.query(Campaign).filter_by(brand_id=brand.id, status="approved").one()
    metrics = session.query(Metric).filter_by(campaign_id=campaign.id).all()
    leads = session.query(Lead).filter_by(brand_id=brand.id).all()
    result = {
        "auth": {"Authorization": f"Bearer {token}"},
        "brand_id": brand.id,
        "workspace_id": brand.workspace_id,
        "metrics": {
            "impressions": sum(m.impressions for m in metrics),
            "clicks": sum(m.clicks for m in metrics),
        },
        "leads": [{"id": lead.id, "score": lead.score} for lead in leads],
    }
    session.close()
    return result

@pytest.fixture()
def auth(seeded):
    return seeded["auth"]

@pytest.fixture()
def other_auth(client, seeded):
    r = client.post("/api/orgs", json={
        "name": "Other Agency", "email": "other@svc.local",
        "password": "secret123", "workspace_name": "Other Lab",
    })
    return {"Authorization": f"Bearer {r.json()['access_token']}"}
```

- [ ] **Step 4: Run tests and verify pass**

```powershell
.venv\Scripts\python.exe -m pytest tests/test_seed.py -q
```

Expected: pass.

- [ ] **Step 5: Verify the seed command**

```powershell
.venv\Scripts\python.exe -m app.seed --reset
```

Expected: prints created org/workspace/brand and demo credentials; rerunning without `--reset` does not duplicate.

- [ ] **Step 6: Commit**

```powershell
git add backend/app backend/tests
git commit -m "feat: domain tables, demo seed, and built-in specialist agents"
```

---

### Task 4: LLM adapter chain with deterministic fixtures

**Files:**
- Create: `backend/app/services/llm/__init__.py`, `base.py`, `schemas.py`, `fixtures.py`, `prompts.py`, `demo.py`, `ollama.py`, `openai_compat.py`, `factory.py`
- Create: `backend/tests/test_llm.py`

**Interfaces:**
- Consumes: `Settings`.
- Produces:
  - `LLMSchemas`: `Source(url,title,fetched_at,excerpt,kind)`, `Competitor(name,positioning,evidence,confidence)`, `Audience(name,pain_points,motivations)`, `Trend(title,summary,source_url)`, `ResearchOutput(business_name,positioning,industry,icp,competitors,audiences,trends,opportunities,sources,simulated)`, `Concept(name,angle,copy_direction,hypothesis)`, `StrategyOutput(audiences,messaging,platforms,kpis,budget_split,concepts,experiments,simulated)`, `CopyVariant(headline,body,cta,concept)`, `CopyOutput(variants,simulated)`.
  - `LLMProvider` protocol: `async chat(system: str, messages: list[dict]) -> str`; `async generate_structured(system: str, prompt: str, schema: type[BaseModel], fixture_key: str, context: dict) -> BaseModel`.
  - `DemoProvider`, `OllamaProvider`, `OpenAICompatibleProvider`, `FallbackProvider(primary, fallback)`, `get_llm() -> LLMProvider`, `llm_health() -> dict`.
  - `fixtures.build(fixture_key: str, context: dict) -> dict`.

- [ ] **Step 1: Write failing provider tests**

```python
import asyncio
from app.services.llm.demo import DemoProvider
from app.services.llm.base import FallbackProvider
from app.services.llm.schemas import ResearchOutput

def test_demo_structured_research_is_valid_and_sourced():
    report = asyncio.run(DemoProvider().generate_structured(
        "research", "profile stripe", ResearchOutput, "research",
        {"brand_name": "Stripe", "url": "https://stripe.com"},
    ))
    assert report.business_name == "Stripe"
    assert report.sources and report.sources[0].kind == "verified"

def test_fallback_provider_uses_demo_on_invalid_json():
    class Broken:
        async def generate_structured(self, *a, **k):
            raise ValueError("invalid json")
        async def chat(self, *a, **k):
            raise RuntimeError("down")
    provider = FallbackProvider(Broken(), DemoProvider())
    report = asyncio.run(provider.generate_structured(
        "research", "x", ResearchOutput, "research", {"brand_name": "Stripe"},
    ))
    assert isinstance(report, ResearchOutput)
```

- [ ] **Step 2: Run and verify failure**

```powershell
.venv\Scripts\python.exe -m pytest tests/test_llm.py -q
```

- [ ] **Step 3: Implement the providers and fixtures**

`DemoProvider` returns `fixtures.build(fixture_key, context)` validated through the schema and sets `simulated=True` on any model that has the field. `OllamaProvider` POSTs `{base_url}/api/chat` with `{"model","messages","stream":false,"format":"json"}` when structured, extracts `message.content`, strips code fences, parses JSON, and validates. `OpenAICompatibleProvider` POSTs `{base_url}/chat/completions` with a Bearer key. `FallbackProvider` catches any exception or `ValidationError` and delegates to the demo provider, setting `simulated=True` on any returned model that has the field. `factory.get_llm()` returns `FallbackProvider(primary, DemoProvider())` where primary is Ollama when `llm_provider=ollama`, OpenAI-compatible when `llm_provider=openai`, and demo otherwise. `llm_health()` reports the configured provider and whether Ollama responds to `GET /api/tags` within 1.5s (never raise).

Fixtures must be realistic and deterministic, keyed by `brand_name`, `objective`, and `industry`; competitors/audiences are hypotheses, while the source list includes the fetched page (when available) as `kind="verified"` and marks the fallback as `simulated=True`.

- [ ] **Step 4: Run tests and verify pass**

```powershell
.venv\Scripts\python.exe -m pytest tests/test_llm.py -q
```

- [ ] **Step 5: Commit**

```powershell
git add backend/app/services/llm backend/tests/test_llm.py
git commit -m "feat: free LLM adapter chain with demo fallback"
```

---

### Task 5: Research pipeline, task records, background execution

**Files:**
- Create: `backend/app/services/research.py`, `backend/app/services/workflow.py`
- Create: `backend/app/api/tasks.py`
- Modify: `backend/app/api/router.py`, `backend/app/main.py` (startup init already present)
- Create: `backend/tests/test_research.py`

**Interfaces:**
- Consumes: `Task`, `TaskEvent`, `ResearchReport`, `Brand`, `get_llm`, `Settings`.
- Produces:
  - `fetch_page(url: str, timeout: float = 8.0) -> dict` returning `{ok, url, title, description, headings, text, fetched_at, error}`. Never raises.
  - `run_research(db, brand, objective, business_url) -> ResearchReport`.
  - `record_event(db, task, type, message, payload=None) -> TaskEvent` (sequential `seq`).
  - `run_task(task_id: str) -> None` (background; loads its own session).
  - `WorkflowRunner.run(task_id: str) -> None` with an internal node list; LangGraph `StateGraph` if importable, otherwise sequential. This task runs only `research`.
  - Endpoints: `POST /api/tasks {brand_id, objective, business_url?} → 202 task`; `GET /api/tasks?brand_id=`; `GET /api/tasks/{id}` (includes `events` and `research`); `POST /api/tasks/{id}/cancel`; optional `GET /api/tasks/{id}/events` SSE.

- [ ] **Step 1: Write failing research/task tests**

```python
def test_create_task_runs_research_with_sources(client, auth, seeded, wait_task):
    r = client.post("/api/tasks", headers=auth, json={
        "brand_id": seeded["brand_id"],
        "objective": "Increase qualified demo bookings",
        "business_url": "https://stripe.com",
    })
    assert r.status_code == 202
    task = wait_task(client, auth, r.json()["id"])
    assert task["status"] == "completed"
    assert task["research"]["sources"]
    assert task["events"][0]["type"] == "status"

def test_research_fetch_failure_falls_back(client, auth, seeded, wait_task, monkeypatch):
    import app.services.research as research
    def boom(url, timeout=8.0):
        return {"ok": False, "url": url, "error": "timeout", "fetched_at": "2026-12-12T00:00:00Z"}
    monkeypatch.setattr(research, "fetch_page", boom)
    r = client.post("/api/tasks", headers=auth, json={
        "brand_id": seeded["brand_id"], "objective": "x",
        "business_url": "https://unreachable.invalid",
    })
    task = wait_task(client, auth, r.json()["id"])
    assert task["status"] == "completed"
    assert task["research"]["simulated"] is True
```

Add a `wait_task` fixture to `tests/conftest.py`; it polls `GET /api/tasks/{id}` up to 30 times with 0.2s sleeps and returns the JSON:

```python
import time

@pytest.fixture()
def wait_task():
    def _wait(client, headers, task_id, attempts=30):
        body = {}
        for _ in range(attempts):
            body = client.get(f"/api/tasks/{task_id}", headers=headers).json()
            if body["status"] in {"completed", "failed", "cancelled"}:
                return body
            time.sleep(0.2)
        raise AssertionError(f"task {task_id} did not finish: {body.get('status')}")
    return _wait
```

- [ ] **Step 2: Run and verify failure**

```powershell
.venv\Scripts\python.exe -m pytest tests/test_research.py -q
```

- [ ] **Step 3: Implement fetch, research, workflow, endpoints**

`fetch_page` uses `httpx.get` with a browser User-Agent, follows redirects, and parses with BeautifulSoup; truncate text to ~8,000 chars. `run_research` builds verified sources from the fetch (URL, title, fetched_at, excerpt) and asks the LLM for the structured report with `simulated` true if the fetch failed. Always persist a `ResearchReport` and emit `status`/`tool`/`artifact` events. `POST /api/tasks` validates the brand belongs to the user's org, creates a `queued` task, adds `BackgroundTasks.add_task(run_task, task.id)`, and returns 202. `run_task` transitions `queued → running → completed|failed` and records a clear error message. Cancellation sets `status="cancelled"` if not terminal; the workflow checks for cancellation between nodes.

- [ ] **Step 4: Run tests and verify pass**

```powershell
.venv\Scripts\python.exe -m pytest tests/test_research.py -q
```

- [ ] **Step 5: Optional SSE endpoint (stretch, 30 minutes max)**

Implement `GET /api/tasks/{id}/events` as `text/event-stream`, emitting stored events then polling every 0.5s until terminal, with a heartbeat comment every 10s. If it takes longer than 30 minutes, leave the endpoint out; polling is the contract used by the frontend.

- [ ] **Step 6: Commit**

```powershell
git add backend/app backend/tests
git commit -m "feat: research pipeline with cited sources and task events"
```

---

### Task 6: Strategy, creatives, images, campaign assembly

**Files:**
- Create: `backend/app/services/strategy.py`, `backend/app/services/creative.py`
- Modify: `backend/app/services/images.py` (add Pollinations + `generate_image`)
- Modify: `backend/app/services/workflow.py` (extend nodes)
- Create: `backend/app/api/campaigns.py`
- Modify: `backend/app/api/router.py`
- Create: `backend/tests/test_workflow.py`, `backend/tests/test_images.py`

**Interfaces:**
- Consumes: `ResearchReport`, `StrategyOutput`, `CopyVariant`, `get_llm`, `Settings`.
- Produces:
  - `run_strategy(db, brand, research, objective) -> StrategyOutput`
  - `run_copy(db, brand, strategy, objective) -> CopyOutput` (`variants` must contain exactly 3)
  - `ImageResult(path: str, url: str, provider: str, is_simulated: bool)`
  - `async generate_image(prompt: str, brand, campaign_id: str, index: int) -> ImageResult`
  - `build_campaign(db, brand, task, research, strategy, copies, images) -> Campaign`
  - Endpoints: `GET /api/campaigns?brand_id=`, `GET /api/campaigns/{id}` returning `{campaign, strategy, research, creatives, approvals}`.
  - Campaign status is `draft`; `sources_json` copied from research; `simulated = research.simulated or strategy.simulated or copies.simulated`.

- [ ] **Step 1: Write failing workflow and image tests**

```python
from pathlib import Path

def test_pipeline_creates_campaign_with_three_copy_and_three_images(client, auth, seeded, wait_task):
    task_id = client.post("/api/tasks", headers=auth, json={
        "brand_id": seeded["brand_id"],
        "objective": "Increase qualified demo bookings",
        "business_url": "https://stripe.com",
    }).json()["id"]
    task = wait_task(client, auth, task_id)
    assert task["status"] == "completed"
    campaign = client.get(f"/api/campaigns/{task['output']['campaign_id']}", headers=auth).json()
    assert campaign["campaign"]["status"] == "draft"
    assert len([c for c in campaign["creatives"] if c["kind"] == "copy"]) == 3
    images = [c for c in campaign["creatives"] if c["kind"] == "image"]
    assert len(images) == 3
    assert all(Path(i["image_url"].replace("/media/", "test_media/")).exists() for i in images)
```

`test_images.py` monkeypatches `httpx.AsyncClient.get` to raise and asserts `provider == "svg"` and the file exists.

- [ ] **Step 2: Run and verify failure**

```powershell
.venv\Scripts\python.exe -m pytest tests/test_workflow.py tests/test_images.py -q
```

- [ ] **Step 3: Implement strategy, copy, images, assembly**

Strategy and copy call `generate_structured` with fixture keys `strategy` and `copy`; ensure `CopyOutput.variants` contains exactly 3 entries, padding/truncating deterministically if a provider returns another count. Image prompts combine headline, brand, and a "clean B2B fintech advertising visual, no embedded text" suffix. `generate_image` tries Pollinations: `GET https://image.pollinations.ai/prompt/{quote(prompt)}?width=1024&height=1024&nologo=true&seed={index}` with a 12s timeout, saves `media/{campaign_id}/image-{index}.jpg`, and returns provider `pollinations`, `is_simulated=False`. On timeout/error, call `make_svg` to write `media/{campaign_id}/image-{index}.svg` and return provider `svg`, `is_simulated=True`. Generate the three images concurrently with `asyncio.gather`; never let one failure abort the others.

Extend the workflow: research → strategy → copy + images → create `Campaign` (`draft`) → link creatives → task `completed` with `output.campaign_id`. Emit `artifact` events for the campaign, strategy, and each creative.

- [ ] **Step 4: Run tests and verify pass**

```powershell
.venv\Scripts\python.exe -m pytest tests/test_workflow.py tests/test_images.py -q
```

- [ ] **Step 5: Commit**

```powershell
git add backend/app backend/tests
git commit -m "feat: campaign strategy, copy, image creatives, and assembly"
```

---

### Task 7: Approval workflow, audit trail, simulated metrics on approval

**Files:**
- Modify: `backend/app/api/campaigns.py`
- Create: `backend/app/services/audit.py`
- Modify: `backend/app/services/metrics.py` (create it here with seeding + aggregate later)
- Modify: `backend/app/api/activity.py` (create)
- Modify: `backend/app/api/router.py`
- Create: `backend/tests/test_approval.py`

**Interfaces:**
- Consumes: `Campaign`, `Approval`, `AuditLog`, `Metric`, current user.
- Produces:
  - `POST /api/campaigns/{id}/approve {comment?}` → campaign with `status="approved"`; `409` if not `draft`; writes `Approval(decision="approved")`, `AuditLog(action="campaign.approved")`, and 7 days of simulated metrics.
  - `POST /api/campaigns/{id}/reject {comment}` → `status="rejected"`; `comment` required (422 when missing); `409` if not `draft`; writes approval + audit.
  - `seed_metrics(db, campaign_id, days=7) -> list[Metric]` deterministic by campaign id.
  - `GET /api/activity?brand_id=` → last 50 `{action, entity_type, entity_id, meta, user_email, created_at}` across audit logs and task events, newest first.

- [ ] **Step 1: Write failing approval tests**

```python
def test_approve_sets_status_audit_and_simulated_metrics(client, auth, draft_campaign, db):
    from app.models import AuditLog, Metric
    r = client.post(f"/api/campaigns/{draft_campaign['id']}/approve", headers=auth, json={"comment": "Ship it"})
    assert r.status_code == 200 and r.json()["status"] == "approved"
    assert db.query(AuditLog).filter_by(action="campaign.approved").count() == 1
    metrics = db.query(Metric).filter_by(campaign_id=draft_campaign["id"]).all()
    assert len(metrics) == 7 and all(m.is_simulated for m in metrics)

def test_second_approval_conflicts(client, auth, draft_campaign):
    client.post(f"/api/campaigns/{draft_campaign['id']}/approve", headers=auth, json={})
    r = client.post(f"/api/campaigns/{draft_campaign['id']}/approve", headers=auth, json={})
    assert r.status_code == 409

def test_reject_requires_comment_and_blocks_approval(client, auth, draft_campaign):
    assert client.post(f"/api/campaigns/{draft_campaign['id']}/reject", headers=auth, json={}).status_code == 422
    r = client.post(f"/api/campaigns/{draft_campaign['id']}/reject", headers=auth, json={"comment": "Off-brand"})
    assert r.json()["status"] == "rejected"
    assert client.post(f"/api/campaigns/{draft_campaign['id']}/approve", headers=auth, json={}).status_code == 409
```

Define the `draft_campaign` fixture in `tests/conftest.py` so it can be reused; it runs the pipeline once per test and returns the draft campaign:

```python
@pytest.fixture()
def draft_campaign(client, seeded, wait_task):
    task_id = client.post("/api/tasks", headers=seeded["auth"], json={
        "brand_id": seeded["brand_id"],
        "objective": "Increase qualified demo bookings",
        "business_url": "https://stripe.com",
    }).json()["id"]
    task = wait_task(client, seeded["auth"], task_id)
    body = client.get(f"/api/campaigns/{task['output']['campaign_id']}",
                      headers=seeded["auth"]).json()
    return body["campaign"]
```

- [ ] **Step 2: Run and verify failure**

```powershell
.venv\Scripts\python.exe -m pytest tests/test_approval.py -q
```

- [ ] **Step 3: Implement approval, audit, metrics, activity**

Use a single transaction per transition. `seed_metrics` derives values from a seeded `random.Random(campaign_id)` so reruns are stable; label every row `is_simulated=True`. Audit rows include `org_id`, `user_id`, `action`, entity IDs, and a JSON meta with the comment. Activity merges audit rows with completed/failed task events, scoped to the brand's org.

- [ ] **Step 4: Run tests and verify pass**

```powershell
.venv\Scripts\python.exe -m pytest tests/test_approval.py -q
```

- [ ] **Step 5: Commit**

```powershell
git add backend/app backend/tests
git commit -m "feat: one-way approval workflow, audit trail, simulated metrics"
```

---

### Task 8: Lead capture, CSV import, dedupe, logistic-regression scoring

**Files:**
- Create: `backend/app/services/scoring.py`, `backend/app/services/leads.py`
- Create: `backend/app/api/leads.py`
- Modify: `backend/app/api/router.py`
- Create: `backend/tests/test_scoring.py`, `backend/tests/test_leads.py`, `backend/tests/fixtures/leads.csv`

**Interfaces:**
- Consumes: `Lead`, `Brand`, `current user`.
- Produces:
  - `LeadFeatures` numeric contract: `source_score`, `company_size`, `seniority`, `engagement_count`, `has_phone`, `budget_signal`.
  - `LeadScorer.default() -> LeadScorer`; `.score(features: dict) -> tuple[int, list[dict]]` where each reason is `{code, label, direction: "positive"|"negative", impact: float}`.
  - `import_csv(db, brand, file_bytes) -> {imported, duplicates, errors: [{row, message}]}`.
  - `create_lead(db, brand, payload) -> Lead`; raises `DuplicateLead` for an existing normalized email in the brand.
  - Endpoints:
    - `POST /api/brands/{id}/leads/import` (multipart `file`)
    - `POST /api/leads {brand_id, name, email, company?, phone?, source?, company_size?, seniority?, engagement_count?, budget_signal?, campaign_id?}`
    - `GET /api/leads?brand_id=&stage=&q=`
    - `PATCH /api/leads/{id} {stage?, score_override?, feedback?}`

- [ ] **Step 1: Write failing scoring and import tests**

```python
def test_score_is_bounded_and_explained():
    from app.services.scoring import LeadScorer
    score, reasons = LeadScorer.default().score({
        "source_score": 0.9, "company_size": 500, "seniority": 2,
        "engagement_count": 6, "has_phone": 1, "budget_signal": 0.8,
    })
    assert 0 <= score <= 100
    assert len(reasons) >= 1
    assert all(r["direction"] in {"positive", "negative"} for r in reasons)
```

`test_leads.py` with `backend/tests/fixtures/leads.csv`:

```csv
name,email,company,source,company_size,seniority,engagement_count,has_phone,budget_signal
Ada Lovelace,ada@example.com,Analytical,referral,900,2,8,1,0.9
Grace Hopper,grace@example.com,Navy,paid,1200,3,4,1,0.7
Ada Duplicate,  ADA@EXAMPLE.COM ,Analytical,referral,900,2,1,0,0.2
Broken Row,not-an-email,Acme,cold,50,0,0,0,0.1
```

```python
def test_csv_import_dedupes_normalized_email(client, auth, seeded):
    files = {"file": ("leads.csv", Path("tests/fixtures/leads.csv").read_bytes(), "text/csv")}
    r = client.post(f"/api/brands/{seeded['brand_id']}/leads/import", headers=auth, files=files)
    body = r.json()
    assert body["imported"] == 2
    assert body["duplicates"] == 1
    assert len(body["errors"]) == 1

def test_manual_duplicate_returns_409(client, auth, seeded):
    payload = {"brand_id": seeded["brand_id"], "name": "Ada", "email": "ada@example.com"}
    assert client.post("/api/leads", headers=auth, json=payload).status_code == 201
    payload["email"] = "  ADA@example.com "
    assert client.post("/api/leads", headers=auth, json=payload).status_code == 409
```

- [ ] **Step 2: Run and verify failure**

```powershell
.venv\Scripts\python.exe -m pytest tests/test_scoring.py tests/test_leads.py -q
```

- [ ] **Step 3: Implement scoring and leads**

Generate 600 synthetic rows with `numpy.random.default_rng(42)` using the feature contract and a known logistic label with mild noise; train `LogisticRegression(max_iter=1000)` on standardized features. `score` returns `round(100 * predict_proba[1])` clamped to 0–100. Reason impact is `coefficient * standardized_feature`; return the two strongest absolute contributors with human-readable labels (e.g., `"Seniority"`, `"Budget signal"`, `"Referral source"`).

Derive `source_score` from the `source` string when a row does not provide it: `referral=0.9`, `organic=0.7`, `paid=0.5`, `cold=0.2`, unknown/default `0.4`. Derive `has_phone` from a non-empty phone. Normalize emails with `strip().lower()`. Enforce uniqueness at the application level within `brand_id` (no DB unique constraint, so the test DB is easy to reset); import processes each row independently and reports row numbers for errors. On create, compute score/reasons; on `score_override`, store the override, set `manual_override=True`, and return a `Manual override` reason. All endpoints verify brand/lead ownership; foreign IDs return 404.

- [ ] **Step 4: Run tests and verify pass**

```powershell
.venv\Scripts\python.exe -m pytest tests/test_scoring.py tests/test_leads.py -q
```

- [ ] **Step 5: Commit**

```powershell
git add backend/app backend/tests
git commit -m "feat: lead capture, CSV dedupe, and explainable LR scoring"
```

---

### Task 9: Dashboard aggregates

**Files:**
- Create: `backend/app/api/dashboard.py`
- Modify: `backend/app/services/metrics.py` (aggregates)
- Modify: `backend/app/api/router.py`
- Create: `backend/tests/test_dashboard.py`

**Interfaces:**
- Consumes: `Metric`, `Campaign`, `Lead`, brand scope.
- Produces `GET /api/brands/{id}/dashboard →`
  ```json
  {
    "totals": {"impressions": 0, "clicks": 0, "spend": 0.0, "ctr": 0.0, "leads": 0,
               "qualified_leads": 0, "meetings": 0, "conversions": 0, "revenue": 0.0},
    "campaigns": [{"id": "...", "name": "...", "status": "...", "impressions": 0,
                   "clicks": 0, "spend": 0.0, "leads": 0, "ctr": 0.0}],
    "leads_by_stage": {"new": 0},
    "score_buckets": {"0-20": 0, "21-40": 0, "41-60": 0, "61-80": 0, "81-100": 0},
    "latest_metric_at": null,
    "simulated": true
  }
  ```

- [ ] **Step 1: Write failing dashboard test**

```python
def test_dashboard_totals_match_seeded_metrics(client, auth, seeded):
    r = client.get(f"/api/brands/{seeded['brand_id']}/dashboard", headers=auth)
    assert r.status_code == 200
    body = r.json()
    assert body["totals"]["impressions"] == seeded["metrics"]["impressions"]
    assert body["totals"]["clicks"] == seeded["metrics"]["clicks"]
    assert body["simulated"] is True
    assert sum(body["score_buckets"].values()) == len(seeded["leads"])

def test_empty_brand_returns_zeros(client, auth):
    ws_id = client.get("/api/workspaces", headers=auth).json()[0]["id"]
    brand = client.post("/api/brands", headers=auth, json={
        "workspace_id": ws_id, "name": "Empty", "website_url": "https://example.com",
        "industry": "Test", "brand_voice": "Neutral",
    }).json()
    body = client.get(f"/api/brands/{brand['id']}/dashboard", headers=auth).json()
    assert body["totals"]["impressions"] == 0
    assert body["latest_metric_at"] is None
```

- [ ] **Step 2: Run and verify failure**

```powershell
.venv\Scripts\python.exe -m pytest tests/test_dashboard.py -q
```

- [ ] **Step 3: Implement aggregates**

Use SQL `SUM`/`COUNT` grouped by campaign and stage, scoped by brand. CTR is `clicks / impressions` rounded to 4 decimals (0 when impressions are 0). Leads counts come from the `Lead` table; qualified leads use stage `qualified`. `latest_metric_at` is the max `updated_at`; `simulated` is true when any metric row is simulated.

- [ ] **Step 4: Run tests and verify pass**

```powershell
.venv\Scripts\python.exe -m pytest tests/test_dashboard.py -q
```

- [ ] **Step 5: Commit**

```powershell
git add backend/app backend/tests
git commit -m "feat: dashboard aggregates with freshness and simulated flag"
```

---

### Task 10: Custom Grok-style agents, chat, supervisor routing

**Files:**
- Create: `backend/app/api/agents.py`, `backend/app/services/agent_chat.py`, `backend/app/services/supervisor.py`
- Modify: `backend/app/api/router.py`
- Create: `backend/tests/test_agents.py`

**Interfaces:**
- Consumes: `Agent`, `Conversation`, `Message`, `Campaign`, `Lead`, `get_llm`.
- Produces:
  - `GET /api/agents` → built-ins + custom, scoped.
  - `POST /api/agents {name, description, system_prompt, tools, output_kind?, provider?, model?}` → agent (slug auto-generated, `is_builtin=False`).
  - `PATCH /api/agents/{id}` (name/prompt/tools/enabled); `DELETE /api/agents/{id}` → 204 for custom only; built-ins return 403.
  - `POST /api/agents/{id}/chat {message, conversation_id?}` → `{conversation_id, message: {role, content, tool_calls, citations}}`.
  - `GET /api/agents/{id}/conversations`.
  - `POST /api/supervisor/message {brand_id, message}` → `{mode: "agent", agent, reply}` when the message starts with `@<slug|name>`, else `{mode: "task", task_id}`.
  - `parse_mention(message: str, agents: list[Agent]) -> Agent | None` (matches `@slug`, `@Name`, or a case-insensitive name prefix).
  - Tool names: `brand_context`, `campaign_data`, `lead_data`, `calculator`, `web_research`.
  - Seeded **Growth CFO** uses `campaign_data`, `lead_data`, `calculator` and answers finance/ROI questions from real DB numbers, with a `simulated` note when the LLM fell back.

- [ ] **Step 1: Write failing agent tests**

```python
def test_create_agent_and_chat_logs_tool_calls(client, auth, seeded):
    agent = client.post("/api/agents", headers=auth, json={
        "name": "Pipeline Analyst",
        "description": "Analyzes funnel conversion",
        "system_prompt": "You are a pipeline analyst.",
        "tools": ["campaign_data", "lead_data"],
    }).json()
    chat = client.post(f"/api/agents/{agent['id']}/chat", headers=auth,
                       json={"message": "Where are we losing leads?"}).json()
    assert chat["message"]["content"]
    assert chat["message"]["tool_calls"]

def test_growth_cfo_answers_with_real_numbers(client, auth, seeded):
    agents = client.get("/api/agents", headers=auth).json()
    cfo = next(a for a in agents if a["slug"] == "growth-cfo")
    chat = client.post(f"/api/agents/{cfo['id']}/chat", headers=auth,
                       json={"message": "What is our CPL and ROI?"}).json()
    assert "CPL" in chat["message"]["content"] or "ROI" in chat["message"]["content"]

def test_builtin_agent_cannot_be_deleted(client, auth, seeded):
    agents = client.get("/api/agents", headers=auth).json()
    cfo = next(a for a in agents if a["slug"] == "growth-cfo")
    assert client.delete(f"/api/agents/{cfo['id']}", headers=auth).status_code == 403

def test_foreign_agent_returns_404(client, auth, seeded, other_auth):
    other_agent = client.post("/api/agents", headers=other_auth, json={
        "name": "Other Org Agent", "description": "Scoped away",
        "system_prompt": "You belong to another org.", "tools": [],
    }).json()
    assert client.post(f"/api/agents/{other_agent['id']}/chat", headers=auth,
                       json={"message": "hi"}).status_code == 404
```

`other_auth` signs up a second org. Also test `supervisor` `@Growth CFO` routing returns `mode="agent"` and a plain objective creates a task.

- [ ] **Step 2: Run and verify failure**

```powershell
.venv\Scripts\python.exe -m pytest tests/test_agents.py -q
```

- [ ] **Step 3: Implement agents, chat, supervisor**

Chat flow: validate ownership → load/create conversation → build a context block from allowed tools (brand name/industry/voice; campaign totals and CPL/ROI; lead counts by stage; `web_research` fetches a URL found in the message) → call `get_llm().chat(system, history + user)` → on provider failure, build a deterministic demo answer from the same context → persist both messages with `tool_calls` and `citations` → return. `tool_calls` entries are `{name, summary}`. The Growth CFO demo answer must compute CPL = spend / leads, ROI = (revenue − spend) / spend, and qualify leads; never invent numbers.

Supervisor: `parse_mention(message, agents)` matches `@slug`, `@Name`, or a case-insensitive name; otherwise creates a campaign task via the existing task endpoint logic. Return 422 for an unknown mention.

- [ ] **Step 4: Run tests and verify pass**

```powershell
.venv\Scripts\python.exe -m pytest tests/test_agents.py -q
```

- [ ] **Step 5: Run the whole backend suite**

```powershell
.venv\Scripts\python.exe -m pytest -q
```

Expected: all backend tests pass. Fix regressions before moving on.

- [ ] **Step 6: Commit**

```powershell
git add backend/app backend/tests
git commit -m "feat: custom agents, Grok-style chat, and supervisor routing"
```

---

### Task 11: Frontend scaffold, authentication, layout, API client

**Files:**
- Create: `frontend/` via Vite, then `src/main.tsx`, `src/App.tsx`, `src/api.ts`, `src/types.ts`, `src/auth.tsx`, `src/styles.css`, `src/components/Layout.tsx`, `src/components/Badge.tsx`, `src/pages/Login.tsx`
- Create: `frontend/vite.config.ts`

**Interfaces:**
- Consumes: backend at `http://127.0.0.1:8000`.
- Produces:
  - `apiFetch<T>(path, options?)` attaching the bearer token and throwing `ApiError(status, detail)`.
  - `AuthProvider` with `login(email,password)`, `logout()`, `user`, `token`; persists token in `localStorage` under `svc_token`.
  - Routes: `/login`, `/` (Command Center), `/campaigns/:id`, `/leads`, `/dashboard`, `/agents`, `/agents/:id/chat`, `/activity`; guarded by auth.
  - `Layout` with sidebar links, brand label, and a persistent "Simulated data" badge.
  - Dark command-center styling in one `styles.css` using CSS variables.

- [ ] **Step 1: Scaffold and install**

From `SVC`:

```powershell
npm.cmd create vite frontend -- --template react-ts
Set-Location frontend
npm.cmd install
npm.cmd install react-router-dom recharts
Set-Location ..
```

Configure the Vite proxy in `frontend/vite.config.ts`:

```ts
server: { proxy: { "/api": "http://127.0.0.1:8000", "/media": "http://127.0.0.1:8000" } }
```

- [ ] **Step 2: Write the auth/layout client code**

Implement `api.ts`, `types.ts`, `auth.tsx`, `App.tsx`, `Layout.tsx`, `Badge.tsx`, `Login.tsx`, and `styles.css`. The login page pre-fills `demo@svc.local` / `demo1234` and shows a "Use demo account" button. If no token, redirect to `/login`; on 401, clear the token and redirect.

- [ ] **Step 3: Build to verify**

```powershell
Set-Location frontend
npm.cmd run build
Set-Location ..
```

Expected: `tsc` and `vite build` succeed (`dist/` created). Fix all type errors before proceeding.

- [ ] **Step 4: Manual smoke**

Start the backend (`backend> .venv\Scripts\python.exe -m uvicorn app.main:app --port 8000`) and frontend (`frontend> npm.cmd run dev`). Log in with the demo account; expect the shell to render and `/api/auth/me` to return the user.

- [ ] **Step 5: Commit**

```powershell
git add frontend
git commit -m "feat: React shell, auth flow, and API client"
```

---

### Task 12: Command center, task timeline, campaign review and approval UI

**Files:**
- Create: `frontend/src/pages/CommandCenter.tsx`, `frontend/src/pages/Campaign.tsx`
- Create: `frontend/src/components/TaskTimeline.tsx`, `SourceList.tsx`, `ScoreBar.tsx` (ScoreBar may be used in Task 13)
- Modify: `frontend/src/App.tsx`, `frontend/src/styles.css`, `frontend/src/types.ts`

**Interfaces:**
- Consumes: `POST /api/tasks`, `GET /api/tasks/{id}`, `GET /api/campaigns/{id}`, approve/reject endpoints, `GET /api/agents`, `POST /api/supervisor/message`.
- Produces:
  - Command center with brand selector, business URL + objective form, example objective chips, "Run growth workflow" button.
  - Live timeline polling `GET /api/tasks/{id}` every 1s until terminal; renders status, tool calls, artifacts, errors.
  - "Ask an agent" chat box using `POST /api/supervisor/message`; `@Growth CFO` routes to the agent and displays the reply with tool-call chips.
  - Campaign page tabs: Strategy, Creatives, Sources & Evidence, Approval. Creatives show copy and images from `/media/...`; sources show URL, fetched time, verified/hypothesis badge. Approve/reject bar calls the API and refreshes state.

- [ ] **Step 1: Implement the screens**

Use plain `fetch` via `apiFetch`; poll with `setInterval` and clear on unmount. Show a clear "Simulated" badge when `research.simulated` or `campaign.simulated` is true, and per-creative provider labels (`Pollinations` / `Local SVG`). Disable approve/reject when the campaign is not `draft`.

- [ ] **Step 2: Build to verify**

```powershell
Set-Location frontend
npm.cmd run build
Set-Location ..
```

- [ ] **Step 3: Manual acceptance**

With both servers running: log in → run the workflow with `https://stripe.com` and "Increase qualified demo bookings for mid-market SaaS" → watch events → open the campaign → confirm 3 copy variants, 3 images, cited sources, strategy sections → approve → status becomes `approved` and metrics appear.

- [ ] **Step 4: Commit**

```powershell
git add frontend
git commit -m "feat: command center, live task timeline, and campaign approval UI"
```

---

### Task 13: Leads, dashboard, agents, activity screens

**Files:**
- Create: `frontend/src/pages/Leads.tsx`, `Dashboard.tsx`, `Agents.tsx`, `Activity.tsx`
- Create: `frontend/src/components/AgentChatDrawer.tsx`, `KpiCard.tsx`
- Modify: `frontend/src/App.tsx`, `frontend/src/styles.css`, `frontend/src/types.ts`

**Interfaces:**
- Consumes: leads endpoints, dashboard endpoint, agents/chat endpoints, activity endpoint.
- Produces:
  - Leads: table with score bar, reason-code popover, stage dropdown, CSV upload, add-lead form, manual score override with feedback. Shows partial-import summary `{imported, duplicates, errors}`.
  - Dashboard: KPI cards (impressions, clicks, spend, CTR, leads, qualified leads, meetings, conversions, revenue), campaign table, leads-by-stage bars, score buckets, data freshness, simulated badge. Use Recharts for a spend/leads trend and a score histogram.
  - Agents: card grid with built-in/custom badges, enable toggle, create/edit form (name, description, system prompt, tool checkboxes), delete for custom agents, and "Chat" opening `AgentChatDrawer`.
  - Activity: merged audit + task-event feed with timestamps and simulated labels.
  - Each page has loading, empty, and error states; no blank screens.

- [ ] **Step 1: Implement the screens**

Keep charts to two Recharts components. Use the exact dashboard fields from Task 9. Score reasons render as chips with positive/negative colors. Agent chat appends messages locally and shows tool-call chips. Built-in agents hide the delete button.

- [ ] **Step 2: Build to verify**

```powershell
Set-Location frontend
npm.cmd run build
Set-Location ..
```

- [ ] **Step 3: Manual acceptance**

Import the fixture CSV → see `imported/duplicates/errors` → open a lead's reasons → override a score → view dashboard totals and simulated badge → chat with Growth CFO and confirm CPL/ROI numbers → create a custom "Competitor Analyst" agent, chat with it → view the activity feed.

- [ ] **Step 4: Commit**

```powershell
git add frontend
git commit -m "feat: leads, dashboard, agent management, and activity screens"
```

---

### Task 14: Demo script, README, end-to-end verification

**Files:**
- Create: `README.md`, `demo.md`
- Modify: `.env.example` if needed
- Create: `backend/tests/fixtures/leads.csv` (if not already created in Task 8)

**Interfaces:**
- Consumes: everything above.
- Produces: reproducible run instructions and a 6-minute demo checklist.

- [ ] **Step 1: Write README and demo script**

README must include: prerequisites (Python 3.12, Node 24, Ollama optional), install commands, seed command, run commands, demo credentials, provider toggles, and the free-only/Higgsfield note. `demo.md` must list the exact 10-step acceptance path from the PRD §12 with the UI actions and expected outcomes, including where the "Simulated" badge appears.

- [ ] **Step 2: Run the full backend suite**

From `backend`:

```powershell
.venv\Scripts\python.exe -m pytest -q
```

Expected: all tests pass, no warnings that indicate failures.

- [ ] **Step 3: Run the frontend build**

From `frontend`:

```powershell
npm.cmd run build
```

Expected: success.

- [ ] **Step 4: Reset and run the demo end to end**

From `backend`:

```powershell
.venv\Scripts\python.exe -m app.seed --reset
.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

From `frontend` in a second terminal:

```powershell
npm.cmd run dev
```

Execute every step in `demo.md`. Record any failure and fix it before claiming completion.

- [ ] **Step 5: Verify git hygiene**

From `SVC`:

```powershell
git status --short
git log --oneline -5
```

Expected: only intended files under `SVC`; no `.env`, DB, media, `node_modules`, or `dist` staged.

- [ ] **Step 6: Commit**

```powershell
git add README.md demo.md docs
git commit -m "docs: run instructions and demo acceptance checklist"
```

---

## Self-Review Notes (completed while writing)

- **Spec coverage:** PRD §12 items map to Tasks 2–13: org/workspace/brand (2), cited research (5), strategy (6), creative variants (6), approve/reject (7), persisted campaign (6–7), lead + score reasons (8), dashboard (9), agent actions (5, 7, 10). §11 "must have" items are covered except real Meta/LinkedIn publishing, deliberately deferred and labelled simulated (6–7, 10).
- **Type consistency:** `campaign_id`, `brand_id`, `task_id`, `conversation_id`, `tool_calls`, `citations`, `is_simulated`, and `simulated` are used consistently across tasks. `WorkflowRunner.run(task_id)` is the single pipeline entry point; later tasks extend its node list rather than renaming it. `generate_image`, `LeadScorer.score`, and `parse_mention` keep the signatures defined in their tasks.
- **Review Focus tests:** each of the five lines names a test in the owning task. Approval conflicts and score bounds are additionally pinned in Tasks 7 and 8.
- **Proportion:** implementation bodies are omitted except where the signature and tests leave a real choice (provider fallback, scoring reason computation, image fallback). Commands and exact response shapes are included because neighboring tasks depend on them.

---

## Execution Handoff

This plan is saved at `docs/superpowers/plans/2026-12-12-universal-ai-growth-platform-mvp.md`.

Recommended execution: **Native** — implement task by task in this session. The tasks are tightly coupled through shared models and interfaces, the deadline is under 24 hours, and a subagent review loop would consume time better spent on the end-to-end demo. After implementation, run the full backend suite and frontend build, then execute `demo.md` once before claiming completion.
