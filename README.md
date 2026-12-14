<div align="center">

<img src="frontend/public/favicon.svg" alt="SVC Growth OS Logo" width="72" height="72" />

# SVC Growth OS

**Autonomous Human + AI Growth Operating System**

*Research any business URL, discover high-intent leads from open data, generate multi-channel campaigns & AI ad visuals, and collaborate with specialist agents — all in one unified workspace.*

[![React 18](https://img.shields.io/badge/Frontend-React%2018%20%2B%20TypeScript-0D6E4E?style=flat-square&logo=react&logoColor=white)](frontend/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI%20%2B%20SQLAlchemy-0D6E4E?style=flat-square&logo=fastapi&logoColor=white)](backend/)
[![NVIDIA Build](https://img.shields.io/badge/AI-NVIDIA%20Build%20NIM%20%2B%20FLUX-10B981?style=flat-square&logo=nvidia&logoColor=white)](https://build.nvidia.com)
[![ML Scoring](https://img.shields.io/badge/ML-scikit--learn%20Lead%20Scorer-09090B?style=flat-square)](backend/app/services/scoring.py)

<br />

<img src="frontend/public/mascots/poses.gif" alt="SVC Growth OS Orchestrator Mascot" width="180" />

</div>

---

## Overview

**SVC Growth OS** replaces fragmented marketing tools (research scrapers, copywriters, ad generators, lead spreadsheets, and analytics dashboards) with a single, end-to-end AI growth platform.

Given a single business URL and objective, the platform:
1. **Researches** the live website and market landscape (with cited Tavily & web-fetch sources).
2. **Strategizes** target audiences, messaging pillars, channel mix, and experiments.
3. **Generates Creatives** — 3 ad copy variants, a 30-second video script, and 3 ad visuals.
4. **Discovers & Scores Leads** — runs open-data local prospecting (`Lead Engine`), captures inbound leads via shareable public forms (`/f/:brandId`), and scores every lead `0–100` using a trained `scikit-learn` logistic regression model with transparent feature explanations.
5. **Collaborates via Specialist Agents** — lets operators chat directly with `Ad & Image Generator`, `Competitor Analyst`, `Creative Director`, `Growth CFO`, or `@mention` any custom agent.

---

## System Architecture

```mermaid
flowchart LR
    UI["React 18 + TypeScript SPA<br/>(Landing, Command Center, Agent Workspace, CRM)"]
    API["FastAPI REST API<br/>(JWT + jti Revocation, Pydantic Validation)"]
    ORCH["6-Stage Campaign Orchestrator<br/>(Research → Strategy → Copy → Video → Visuals → Review)"]
    LLM["NVIDIA Build / OpenAI-Compatible LLM<br/>(Per-Task Model Routing)"]
    IMG["NVIDIA NIM Image Gen (FLUX) / Pollinations<br/>(Inline Ad Visuals → /media)"]
    ML["scikit-learn LeadScorer<br/>(StandardScaler + LogisticRegression)"]
    DB[("SQLite / SQLAlchemy<br/>+ Fernet-Encrypted Credentials")]

    UI <--> API
    API --> ORCH
    API --> LLM
    API --> IMG
    API --> ML
    ORCH --> LLM
    ORCH --> IMG
    API <--> DB
```

---

## Specialist Agent Team

| Mascot | Agent | Role & Capabilities |
| :---: | :--- | :--- |
| <img src="frontend/public/mascots/portraits/orchestrator.png" width="44" /> | **Orchestrator** | Routes objectives across the 6-stage campaign pipeline or delegates `@Name` mentions to specialists with live telemetry. |
| <img src="frontend/public/mascots/portraits/creative.png" width="44" /> | **Ad & Image Generator** | Produces structured ad copy (Headline, Primary Text, Visual Prompt, CTA) and generates real ad visuals via NVIDIA NIM (`flux-3-image-klein` / `flux`) rendered inline in chat. |
| <img src="frontend/public/mascots/portraits/research.png" width="44" /> | **Competitor Analyst** | Benchmarks positioning, pricing, and checkout/conversion wedges grounded in live research sources. |
| <img src="frontend/public/mascots/portraits/strategy.png" width="44" /> | **Creative Director** | Crafts multi-angle hooks, proof points, and CTAs tailored to target buyer personas. |
| <img src="frontend/public/mascots/portraits/analytics.png" width="44" /> | **Growth CFO** | Computes live workspace CPL, ROI, qualification rates, and budget reallocation recommendations. |
| <img src="frontend/public/mascots/portraits/leadgen.png" width="44" /> | **Lead Engine** | Prospects real local businesses from open data (no API key required) and imports scored leads into the CRM. |

---

## Key Features & Pages

- **Editorial Landing Page (`/login`)**: Dark-and-emerald editorial hero (*"The future of growth is human + AI"*), interactive sections (`Choose Your Adventure`, `AI Changing Growth & Outbound`, `GenAI Workflow Execution`), cookie consent, and sign-in modal with one-click demo access.
- **Command Center (`/`)**: Launch 6-stage campaign workflows from any URL + objective, or route `@Name` prompts to specialist agents.
- **Agent Workspace (`/agents`)**: Three-pane real-time AI workspace with animated mascots, conversation history, live workflow stage tracker, formatted markdown responses, and inline generated ad image previews.
- **Campaign Review (`/campaigns/:id`)**: Inspect Strategy, Creatives (copy, video script, visuals), Sources & Evidence, and Approve/Reject drafts with audit logging.
- **Leads CRM (`/leads`) & Public Capture Form (`/f/:brandId`)**: Manage pipeline stages, import CSVs, share unauthenticated public capture forms, review 0–100 ML fit scores with reason badges, and apply bounded manual score overrides.
- **Lead Engine (`/discover`)**: Open-data outbound business prospecting with market/category filters, offline sample mode, and selective CRM import.
- **Performance Dashboard (`/dashboard`)**: Recharts visualizations for campaign spend vs. leads, score distributions, stage breakdowns, and KPI cards.
- **Activity Audit Trail (`/activity`)**: Chronological log of task events, campaign approvals, lead updates, and agent CRUD with actor email attribution.
- **Encrypted Integrations (`/integrations`)**: Per-organization Fernet-encrypted storage for **NVIDIA Build / OpenAI-compatible LLM** (with per-task model routing), **Image Generation API** (NVIDIA NIM FLUX / OpenAI `/images/generations`), **Tavily Search**, and **Google Workspace OAuth** (Gmail & Calendar).

---

## Security & Engineering Highlights

- **Zero Silent Demo Fallbacks for Configured LLMs:** When a live LLM or Image API key is saved, `FallbackProvider` is bypassed so real model responses and real upstream errors surface transparently.
- **Authentication & Token Revocation:** PBKDF2-SHA256 password hashing (120,000 iterations), HS256 JWTs with unique `jti` claims, and server-side revocation via `POST /api/auth/logout`.
- **Per-Org Credential Encryption:** API keys and OAuth secrets are encrypted at rest using Fernet (`integrations.py`) and masked (`••••XXXX`) on all API responses.
- **Strict Input Validation:** Pydantic validators enforce `http://`/`https://` URLs on tasks, non-empty trimmed objectives/messages, `0–100` bounds on lead score overrides, and `1–100` bounds on discovery `max_leads`.
- **XSS-Safe Message Formatting:** Custom React `FormattedMessage` renderer parses bold labels, headings, lists, code, and `/media/...` image previews without `dangerouslySetInnerHTML`.

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 18, TypeScript 5.7, Vite 6, React Router 6, Recharts 2, Motion, Lucide React |
| **Backend** | Python 3.12, FastAPI, SQLAlchemy 2, Pydantic v2, HTTPX, BeautifulSoup4 |
| **AI & ML** | NVIDIA Build NIM (`integrate.api.nvidia.com/v1` + `ai.api.nvidia.com/v1/genai`), OpenAI-compatible APIs, Tavily Search, scikit-learn (`StandardScaler` + `LogisticRegression`) |
| **Auth & Security** | PyJWT, Cryptography (Fernet), PBKDF2-HMAC-SHA256 |

---

## Quickstart (Local Development)

### 1. Backend (FastAPI)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```

### 2. Frontend (Vite + React)

```powershell
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173** and sign in with the seeded demo workspace:
- **Email:** `demo@svc.local`
- **Password:** `demo1234`

### 3. Run Tests & Production Build

```powershell
# Backend test suite
cd backend
.\.venv\Scripts\python.exe -m pytest -q

# Frontend TypeScript check & Vite build
cd frontend
npm run build
```

---

## Repository Structure

```text
├── backend/
│   ├── app/
│   │   ├── api/            # Auth, brands, tasks, campaigns, leads, agents, activity, integrations, public
│   │   ├── services/       # Workflow, research, strategy, creative, images, discovery, scoring, agent_chat
│   │   │   └── llm/        # Provider factory, OpenAI-compat/NVIDIA client, Ollama, schemas, fixtures
│   │   ├── models.py       # SQLAlchemy ORM models
│   │   ├── security.py     # PBKDF2 hashing, JWT + jti revocation
│   │   └── seed.py         # Demo workspace & 4 built-in specialist agents
│   └── tests/              # Pytest suite (auth, workflow, scoring, integrations, security & validation)
└── frontend/
    ├── public/
    │   ├── favicon.svg     # Custom geometric brand icon
    │   └── mascots/        # Animated GIFs, state PNGs, and specialist portraits
    └── src/
        ├── components/     # Layout, BrandLogo, FormattedMessage, IntegrationEditor, AgentMascot, landing/
        └── pages/          # Login (Landing), CommandCenter, AgentWorkspace, Leads, Discover, Dashboard, Campaign, Agents, Activity, Integrations
```

---

## Author

Built by **Vaibhav Sharma** ([@vaibhavsharma3649-netizen](https://github.com/vaibhavsharma3649-netizen)).
