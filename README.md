<div align="center">

<img src="frontend/public/favicon.svg" alt="SVC Growth OS Logo" width="72" height="72" />

# SVC Growth OS

### Autonomous Multi-Agent Growth Operating System — From Live URL Research to FLUX Ad Visuals in One Workspace

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI_0.115-0D6E4E?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React_18_+_TypeScript-0D6E4E?style=for-the-badge&logo=react&logoColor=white)](https://react.dev/)
[![NVIDIA Build](https://img.shields.io/badge/LLM-NVIDIA_Build_API-161B18?style=for-the-badge&logo=nvidia&logoColor=76B900)](https://build.nvidia.com/)
[![FLUX Image Gen](https://img.shields.io/badge/Visuals-FLUX_Image_Gen-161B18?style=for-the-badge)](https://build.nvidia.com/)
[![Tests](https://img.shields.io/badge/Tests-Pytest_+_Vite_Build-00B77C?style=for-the-badge)](backend/tests/)
[![Author](https://img.shields.io/badge/Built_by-Vaibhav_Sharma-09110E?style=for-the-badge&logo=github)](https://github.com/vaibhavsharma3649-netizen)

<br />

<img src="frontend/public/mascots/poses.gif" alt="SVC Growth OS Orchestrator Mascot" width="128" />

*Enter a business URL and an objective. SVC Growth OS researches the company, discovers high-intent leads, drafts positioning strategy, writes structured ad copy, generates studio-grade FLUX visuals, and routes specialist tasks in real time.*

[Product Tour](#-visual-product-tour) • [Architecture](#-system-architecture) • [Agent Roster](#-specialist-agent-team) • [Security & Engineering](#-security--engineering-rigor) • [Quickstart](#-quickstart)

</div>

---

## Why SVC Growth OS?

Modern growth teams stitch together five disconnected tools—scrapers, enrichment databases, chat LLMs, ad-copy docs, and image generators—losing context at every handoff. **SVC Growth OS** unifies the entire revenue and campaign lifecycle into a single, human-in-the-loop multi-agent operating system:

- **One-Click 6-Stage Campaign Pipeline:** Input a brand URL and objective to stream **Research → Strategy → Copy → Video → Visuals → Human Review** over Server-Sent Events (SSE).
- **Real AI + Zero-Friction Resilience:** Connects directly to **NVIDIA Build** (OpenAI-compatible LLMs such as `mistralai/mistral-large-4-1t-a52b`) and **NVIDIA FLUX** image endpoints, while supporting labelled deterministic fallbacks if no API key is configured.
- **Direct `@Mention` Specialist Routing:** Summon any specialist (`@Ad & Image Generator`, `@Growth CFO`, `@Creative Director`, `@Competitor Analyst`, `@Lead Generation Agent`) directly in chat or the Command Center with structured, formatted outputs.
- **Built-In B2B Lead Engine & Public Capture:** Discover companies from open data, score ICP fit, manage funnel stages (`New` → `Qualified` → `Contacted` → `Converted`), and embed public lead forms.

---

## Visual Product Tour

> Every screenshot below was captured live from the running application (`http://localhost:5173/`).

### 1. Editorial Landing Experience
A dark-to-light editorial entry page introducing the **human + AI** growth workflow, transitioning smoothly into interactive product cards.

| Hero Section | Interactive Editorial Panel |
| :---: | :---: |
| ![Landing Hero](docs/screenshots/01-landing-hero.png) | ![Landing Editorial](docs/screenshots/02-landing-editorial.png) |

---

### 2. Command Center & Live Multi-Agent Workspace
Launch full 6-stage growth workflows from a single URL or route `@mention` prompts directly to specialist agents with live NVIDIA Build LLM reasoning and **FLUX** image generation.

| Command Center | Agent Workspace (Live FLUX Ad Visual) |
| :---: | :---: |
| ![Command Center](docs/screenshots/03-command-center.png) | ![Agent Workspace Image Generation](docs/screenshots/04-agent-workspace-image-gen.png) |

---

### 3. Lead Engine, Analytics Dashboard & Encrypted Integrations
Discover leads from open data, track CPL / ROI / conversion metrics across campaigns, and manage per-organization encrypted credentials.

| Lead Engine | Analytics Dashboard |
| :---: | :---: |
| ![Lead Engine](docs/screenshots/05-lead-engine.png) | ![Dashboard](docs/screenshots/06-dashboard.png) |

<details>
<summary><strong>View Encrypted Integrations Vault Screenshot</strong></summary>

<br />

![Integrations Vault](docs/screenshots/07-integrations.png)

</details>

---

## System Architecture

```mermaid
flowchart LR
    U["Operator / Browser<br/>React 18 + TypeScript + Tailwind"] -->|HTTPS / REST + SSE| API["FastAPI Backend<br/>Auth · Validation · SSRF Guard"]
    API --> ORCH["Orchestrator &<br/>6-Stage Pipeline"]
    API --> ROUTER["@Mention<br/>Specialist Router"]

    ORCH --> RES["Web Research<br/>(Live Fetch / Tavily)"]
    ORCH --> LLM["NVIDIA Build LLM<br/>(OpenAI-Compatible)"]
    ORCH --> IMG["NVIDIA FLUX<br/>Image Generation"]
    ROUTER --> LLM
    ROUTER --> IMG

    API --> DB[("SQLite<br/>Workspaces · Leads · Runs")]
    API --> VAULT["AES-GCM Credential Vault<br/>(Per-Org Encrypted Keys)"]
    IMG --> MEDIA["/media/* Static Store"]
```

---

## Specialist Agent Team

| Mascot | Agent | `@Handle` | Core Responsibility |
| :---: | :--- | :--- | :--- |
| <img src="frontend/public/mascots/portraits/orchestrator.png" width="38" alt="Orchestrator" /> | **Orchestrator** | `@Orchestrator` | Coordinates multi-stage runs, delegates sub-tasks, and streams live status events |
| <img src="frontend/public/mascots/portraits/campaign.png" width="38" alt="Campaign Agent" /> | **Campaign Agent** | `@Campaign Agent` | Packages deliverables and pauses at Stage 6 for human approval before launch |
| <img src="frontend/public/mascots/portraits/research.png" width="38" alt="Research Agent" /> | **Research Agent** | `@Research Agent` | Fetches target URLs, extracts positioning & ICP signals with cited sources |
| <img src="frontend/public/mascots/portraits/strategy.png" width="38" alt="Strategy Agent" /> | **Strategy Agent** | `@Strategy Agent` | Synthesizes channel strategy, audience angles, and offer positioning |
| <img src="frontend/public/mascots/portraits/creative.png" width="38" alt="Creative Agent" /> | **Creative Director** | `@Creative Director` | Crafts structured **Headline**, **Primary Text**, and **Visual Prompt** ad variants |
| <img src="frontend/public/mascots/portraits/creative.png" width="38" alt="Ad & Image Generator" /> | **Ad & Image Generator** | `@Ad & Image Generator` | Generates studio-grade ad visuals via NVIDIA FLUX (`ai.api.nvidia.com`) & Pollinations |
| <img src="frontend/public/mascots/portraits/video.png" width="38" alt="Video Agent" /> | **Video Agent** | `@Video Agent` | Scripts short-form product & social video storyboards |
| <img src="frontend/public/mascots/portraits/leadgen.png" width="38" alt="Lead Generation Agent" /> | **Lead Generation Agent** | `@Lead Generation Agent` | Discovers B2B prospects from open data and scores ICP fit |
| <img src="frontend/public/mascots/portraits/linkedin.png" width="38" alt="LinkedIn Agent" /> | **LinkedIn Agent** | `@LinkedIn Agent` | Writes executive thought-leadership posts and outbound sequences |
| <img src="frontend/public/mascots/portraits/calendar.png" width="38" alt="Calendar Agent" /> | **Calendar Agent** | `@Calendar Agent` | Schedules campaign milestones, follow-ups, and `.ics` / Google Calendar reminders |
| <img src="frontend/public/mascots/portraits/analytics.png" width="38" alt="Analytics & CFO" /> | **Analytics / Growth CFO** | `@Growth CFO` | Evaluates spend, CPL, qualified leads, revenue, and ROI with actionable recommendations |

---

## Security & Engineering Rigor

- **Encrypted Integration Vault:** API keys (NVIDIA Build, Image Gen, Tavily, Google OAuth) are encrypted at rest with **AES-GCM** per organization and are **never returned** to the browser after saving (masked as `••••XXXX`).
- **Authentication & Session Hygiene:** Passwords hashed via **PBKDF2-HMAC** with signed session tokens and strict workspace/organization isolation on every query.
- **SSRF & Input Hardening:** URL fetchers validate schemes and block private/loopback/link-local IP ranges; Pydantic schemas strictly validate all API payloads.
- **Automated Verification:** Comprehensive `pytest` suite (`test_integration`, `test_llm_routing`, `test_workflow`, `test_discovery`, `test_public_leads`, `test_security_and_validation`) plus strict TypeScript (`tsc`) & Vite production builds.

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 18, TypeScript, Vite, Tailwind CSS, `motion` (Framer Motion), Lucide Icons |
| **Backend** | Python 3.11+, FastAPI, Pydantic v2, SQLite, Server-Sent Events (SSE), `httpx` |
| **AI & Media** | NVIDIA Build OpenAI-compatible API, NVIDIA FLUX (`ai.api.nvidia.com/v1/genai/...`), Tavily Search, Pollinations fallback |
| **Security** | AES-GCM (`cryptography`), PBKDF2-HMAC, SSRF IP/Host filtering, CORS allowlists |

---

## Quickstart

### 1. Start the Backend (`FastAPI`)
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 2. Start the Frontend (`Vite + React`)
```bash
cd frontend
npm install
npm run dev
```
Open **[http://localhost:5173](http://localhost:5173)** and click **Try Demo Account** (or sign in with `demo@svc.local` / `demo1234`).

### 3. Connect Live AI Models (Optional)
Navigate to **Integrations** in the sidebar:
- **NVIDIA Build LLM:** Base URL `https://integrate.api.nvidia.com/v1`, your `nvapi-...` key, and a model such as `mistralai/mistral-large-4-1t-a52b`.
- **Image Generation:** Your `nvapi-...` image key, Base URL `https://ai.api.nvidia.com/v1`, and a FLUX model (e.g., `black-forest-labs/flux.1-dev` or `black-forest-labs/flux-3-image-klein`).

### 4. Run Tests
```bash
cd backend
pytest -q
```

---

## Repository Structure

```text
├── backend/
│   ├── app/
│   │   ├── api/            # Auth, campaigns, agents, leads, discovery, integrations, public forms
│   │   ├── services/       # Orchestrator, LLM routing, FLUX image gen, research, scoring, vault
│   │   ├── models.py       # SQLite schema & workspace models
│   │   └── security.py     # PBKDF2-HMAC, AES-GCM vault, SSRF guards
│   └── tests/              # Unit, integration, routing, and security test suites
├── frontend/
│   ├── public/             # Brand favicon.svg & animated agent mascots
│   └── src/
│       ├── components/     # Editorial landing sections, AgentMascot, FormattedMessage, Layout
│       └── pages/          # CommandCenter, AgentWorkspace, Leads, Discover, Dashboard, Integrations
├── docs/
│   └── screenshots/        # Live captured screenshots of every core workflow
└── README.md
```

---

<div align="center">

**Built with precision by [Vaibhav Sharma](https://github.com/vaibhavsharma3649-netizen)**

*SVC Growth OS — Human Judgment + Autonomous AI Execution*

</div>
