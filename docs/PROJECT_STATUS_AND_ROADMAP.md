# Universal AI Growth Platform — Status and Roadmap

Last updated: 2026-12-13

- Branch: `mvp-demo`
- Base commit: `13ec42a docs: run instructions, demo acceptance checklist, and scoped agent test fix`
- Working tree: uncommitted real-integration work (setup wizard, Tavily, Google OAuth, Lead Engine)
- Backend tests: 44 passing
- Frontend production build: passing
- Demo data: reset to the seeded Northstar Agency workspace before handoff

## 1. Executive summary

We have a working, tested MVP of an AI growth-operations demo. It covers multi-tenant auth, a
campaign workflow, research with sources, strategy and creatives, approval, lead scoring, a
dashboard, custom agents, and an activity feed.

It is now **partly real**: users can save per-workspace API keys after login, Tavily provides live
research, Google OAuth connects a real Google account, and Lead Engine discovers real local-business
leads from open data. It is **not yet a complete inbound-to-meeting product**: a hosted public form
now captures leads, but Gmail sending and Calendar event creation are not wired, campaign metrics are
synthetic, and there is no embeddable widget, reminder scheduler, or Excel round-trip.

The next version should stop adding simulated agents and finish the real inbound-to-meeting loop:

```text
Website form / Lead Engine / Excel
        -> Lead captured and scored
        -> Reminder and follow-up
        -> Meeting booked in Google Calendar
        -> Outcome and revenue tracked
        -> Dashboard and audit trail
```

Google OAuth is implemented for connection and refresh. WhatsApp is intentionally **not** built
because there is no WhatsApp Business account; Instagram has external approval constraints. MCP is a
useful way to expose this system's tools to agents, but it does not replace OAuth or create a lead
source by itself.

## 2. What is built today

### 2.1 Backend

- FastAPI app with SQLite, SQLAlchemy, and Pydantic settings.
- JWT authentication with `org_id`, `workspace_id`, and role claims.
- Organization -> workspace -> brand tenancy. Cross-tenant lookups return 404.
- Domain tables for orgs, workspaces, brands, users, tasks, research reports, campaigns,
  creatives, approvals, leads, metrics, agents, conversations, messages, and audit logs.
- Demo seed with Northstar Agency, Growth Lab, Stripe, an approved campaign, six creatives,
  fourteen days of simulated metrics, six leads, and three built-in agents.
- Background campaign workflow with task events:
  - Research fetch with sources and labelled fallback.
  - Strategy generation.
  - Three copy variants and three image concepts.
  - A 30-second video script with hook, beats, shot list, captions, and CTA.
  - Pollinations image attempt with local SVG fallback.
  - Campaign draft creation.
- One-way campaign approval/rejection with audit logging.
- Synthetic metrics seeded when a campaign is approved.
- CSV lead import, normalized-email deduplication, lead scoring, score reasons, stage changes, and
  manual score override with feedback.
- Dashboard totals, campaign rows, lead stages, score buckets, freshness, and simulated flag.
- Built-in Competitor Analyst, Growth CFO, and Creative Director agents.
- Custom agent CRUD, chat, tools, citations, and supervisor mention routing.
- Activity feed combining audit logs and workflow events.
- Demo/Ollama/OpenAI-compatible LLM providers with demo fallback.
- Encrypted per-organization integration settings for Tavily, Google OAuth, and OpenAI-compatible
  endpoints. Secrets are masked in API responses.
- NVIDIA Build / OpenAI-compatible routing uses the saved org config and selects a separate model
  for research, strategy, copy, script, and agent chat, with the default model as fallback.
- Tavily search results are added as real cited sources to campaign research when configured.
- Google OAuth connect/callback/refresh flow with encrypted refresh-token storage.
- Lead Engine discovery: real local-business search from free open data, normalized and scored, with
  a separate import step and duplicate protection by external ID.
- Hosted public lead form at `/f/<brand-id>` with no login, a public brand-info endpoint, inbound
  lead creation, normalized-email dedupe, a honeypot, inbound notes, and immediate scoring.

### 2.2 Frontend

- React 18, TypeScript, Vite, React Router, and Recharts.
- Login and protected app shell.
- Command Center with workflow runner, live task timeline, and supervisor chat.
- Campaign review with Strategy, Creatives, Sources, and Approval tabs. Creatives include copy,
  images, and a video script section labelled "Script only. No video is generated."
- Leads table with score bars, reasons, stage changes, CSV import, manual add, and score override.
- Dashboard with KPIs, campaign bars, score distribution, and stage counts.
- Agents page with built-in/custom cards, enable/disable, edit, delete, and chat drawer.
- Activity page with simulated labels.
- Post-login setup wizard with demo-skip.
- Integrations page with save/test/remove and Google connect/reconnect.
- Lead Engine page with live search, offline sample, result review, and selective import.
- Public lead form page with a share/copy link from the Leads page and inbound notes shown in the
  pipeline table.
- Dark responsive design system.

### 2.3 Verification already completed

- `50 passed` from `backend`: `.venv\Scripts\python.exe -m pytest -q`
- Frontend build succeeded: `npm.cmd run build`
- API smoke test verified:
  - login and brand listing
  - task creation and polling to completion
  - research, strategy, copy, and images
  - campaign approval and `409` on duplicate approval
  - CSV import with duplicates and invalid rows
  - lead creation, scoring, stage update, override, and duplicate rejection
  - dashboard totals
  - Growth CFO chat
  - supervisor mention routing
  - custom agent create/update/delete
  - activity feed
  - encrypted Tavily save/mask/delete and org scoping
  - Google connect URL, missing-credential handling, callback errors, and OAuth-wait status
  - Lead Engine offline sample discovery, selective import, duplicate import, and tenancy
  - public brand info, public lead capture, duplicate response, honeypot, and invalid email rejection

## 3. Honest limitations

These are the reasons the current demo does not yet meet the "real lead generation" expectation:

- Leads enter through the UI, CSV upload, Lead Engine discovery, or the hosted public form. There is
  no embeddable widget or inbound webhook yet.
- No Excel `.xlsx` export or import; only CSV.
- No reminders, follow-up queue, or notification scheduler.
- Google OAuth is connected and refresh tokens are stored, but Gmail sending, Calendar event
  creation, meeting outcomes, and token revocation are not implemented yet.
- No WhatsApp connection. This is a deliberate product decision because there is no WhatsApp
  Business account; do not add it unless the requirement changes.
- No Instagram or YouTube trend ingestion.
- Campaign performance metrics are synthetic.
- Agent chat uses demo fixtures by default.
- No MCP server exposes this platform to external AI clients yet. Lead Engine already exposes its own
  MCP server, which is the integration story we can demonstrate.
- No background reminder worker; anything scheduled would currently need a manual check.
- Lead Engine upstream 1.4.1 has two Overture compatibility bugs: `# nosec` comments inside DuckDB
  SQL and the old `categories.primary` field. The backend strips those comments and maps the field to
  `taxonomy.primary`; revisit this when upstream fixes it.

Important: a lead form captures demand. It does not create demand. "Real lead generation" still
requires traffic, outreach, or a lead source.

## 4. Real versus simulated

| Area | Current state | Real in the next version |
|---|---|---|
| API keys | Post-login setup wizard; encrypted per org | Same, with key rotation and audit |
| Lead capture | Manual, CSV, Lead Engine discovery, hosted public form | Embeddable widget, webhook, Excel, consent/UTM metadata |
| Lead discovery | Live local-business search from open data | Same, with saved searches and scheduled runs |
| Lead scoring | Local heuristic model plus Lead Engine tier/score | Same, plus conversion feedback |
| Campaign research | Live page fetch + Tavily when configured | Same, with source quality checks |
| Strategy and copy | Demo fixtures or configured LLM; per-task models supported | Ollama/OpenAI-compatible or demo |
| Images | Pollinations or local SVG | Same; provider shown per asset |
| Video scripts | 30-second script in each campaign | Reel URL/transcript input and multiple script lengths |
| Campaign metrics | Synthetic after approval | Real ad-platform imports later |
| Email | Google OAuth connected; sending not built | Gmail API send plus `mailto:` fallback |
| Calendar | Google OAuth connected; events not built | Calendar API events plus `.ics` fallback |
| WhatsApp | Not planned | Not planned unless a Business account is available |
| Instagram trends | None | Owned-account Graph API or manual URL analysis |
| YouTube trends | None | YouTube Data API |
| Agent tools | In-process Python functions; Lead Engine MCP | MCP tools with auth and audit |
| Reminders | None | In-app queue, email, and `.ics` |

## 5. Current architecture

```text
Browser (React/Vite)
   |
   |  JSON + Bearer JWT
   v
FastAPI
   |
   +-- Auth / tenancy
   +-- Campaign workflow ---- Research / Strategy / Creative / Images
   +-- Leads + scoring + Lead Engine discovery
   +-- Integrations ---- encrypted Tavily / Google / OpenAI settings
   +-- Dashboard + activity
   +-- Agents + supervisor
   |
   +-- SQLite
   +-- local media/ (SVG and downloaded images)
   +-- optional Tavily, Google OAuth, Ollama, or OpenAI-compatible endpoint
   +-- Lead Engine (installed Python package, open-data search)
```

The workflow is intentionally single-process. SQLite and FastAPI background tasks are enough for a
demo, but not for reliable multi-user scheduling or high-volume lead ingestion.

## 6. Real integrations: how each one works

### 6.1 Google OAuth: free, but requires a Google Cloud project

Google OAuth is the right long-term path for both Gmail and Google Calendar. It is free to create,
but needs a Google Cloud project and OAuth client credentials.

Setup:

1. Create a Google Cloud project.
2. Enable the Gmail API and Google Calendar API.
3. Configure the OAuth consent screen.
4. Create an OAuth client of type "Web application".
5. Add a local redirect URI:
   `http://localhost:8000/api/integrations/google/callback`
6. Add scopes:
   - `openid`
   - `email`
   - `profile`
   - `https://www.googleapis.com/auth/gmail.send`
   - `https://www.googleapis.com/auth/calendar.events`
7. Save the client ID and secret in the post-login setup wizard or Integrations page.
8. Add test users while the app is in testing mode.

Implemented today:

```text
GET  /api/integrations/google/connect
     -> returns the Google consent URL

GET  /api/integrations/google/callback
     -> exchanges code for access + refresh token
     -> encrypts and stores tokens per organization
     -> redirects back to /integrations

POST /api/integrations/google/test
     -> refreshes the access token and verifies the connection

DELETE /api/integrations/google
     -> deletes stored credentials
```

Token revocation is not implemented yet. Use the refresh token to obtain short-lived access tokens.
Encrypt tokens at rest. Never send refresh tokens to the browser or put them in an LLM prompt.

Free-tier caveats:

- Apps in "Testing" mode are limited to added test users.
- Refresh tokens for external testing apps can expire after about seven days.
- Production use of Gmail/Calendar scopes may require Google verification.
- Gmail sending quotas apply. Check current Google limits before promising volume.

Alternative with no OAuth client: Gmail SMTP using an App Password. It is free but requires 2-Step
Verification and stores a long-lived password. OAuth is safer and more impressive in an interview.

### 6.2 Gmail reminders

Recommended flow:

1. User connects Google in Integrations.
2. User creates a reminder for a lead with a due time and message.
3. Backend stores the reminder as `pending`.
4. A scheduler or manual "Send now" action sends through Gmail API.
5. The reminder becomes `sent` or `failed`.
6. The activity feed records the attempt.

Free fallback when OAuth is not configured:

- Generate a `mailto:` link with the recipient, subject, and body.
- Generate an `.ics` reminder/event file.
- Show both in the UI so the user can send from their own Gmail without storing credentials.

This fallback is genuinely useful and should be shipped before OAuth is wired.

### 6.3 Google Calendar and meetings

Recommended flow:

1. User connects Google Calendar through the same OAuth flow.
2. User books a meeting from a lead.
3. Backend creates a Calendar event with the lead, time, duration, notes, and optional Google Meet.
4. Meeting is stored with `scheduled`, `held`, `no_show`, `won`, or `lost`.
5. Lead stage moves to `meeting`.
6. Reminder can be created automatically before the meeting.

Free fallback with no credentials:

- Google Calendar template URL:
  `https://calendar.google.com/calendar/render?action=TEMPLATE&text=...&dates=...`
- Downloadable `.ics` file.
- Both are real calendar actions, but they require the user to click and save.

### 6.4 Website form and inbound leads

Implemented:

- Hosted public form at `/f/<brand-id>`.
- `GET /api/public/brands/<brand-id>` for the form's brand name.
- `POST /api/public/brands/<brand-id>/leads` with no login.
- Captures name, email, company, phone, and a message stored as lead notes.
- Honeypot field; invalid emails return 422.
- Deduplicates by normalized email per brand.
- Scores immediately and shows the lead in the pipeline with source `website`.
- Leads page displays the public link and a copy button.

Still to add:

- Embeddable HTML/JS snippet for the customer's website.
- Page URL, UTM parameters, and consent metadata.
- Basic per-IP rate limiting and bot protection beyond the honeypot.
- Notification when a new inbound lead arrives.

This turns the product from "a dashboard" into a real inbound lead capture system.

### 6.5 Excel

- Add `.xlsx` export using `openpyxl`.
- Add `.xlsx` import and column mapping.
- Keep CSV support.
- Export pipeline fields: name, email, company, phone, source, stage, score, reasons, owner,
  next follow-up, meeting time, deal value, and UTM values.
- Desktop Excel cannot be live-synced safely. "Excel integration" means file import/export unless
  we use Google Sheets or Microsoft Graph.

### 6.6 Lead Engine outbound discovery

Lead Engine (`https://github.com/Dukotah/leadgen`) is installed as a pinned Python package and used
through its `leadgen.agent` toolkit. It searches free open data for local businesses with weak or
missing websites, audits their sites, checks emails, and returns tiered leads.

Implemented:

- `POST /api/brands/<brand-id>/leads/discover` with market, lead type, business types, and max leads.
- `GET /api/discovery/options` for lead types and examples.
- Offline sample mode for a safe demo.
- A separate import step with duplicate protection by `external_id`.
- A Lead Engine page that shows tier, score, problem, contact data, and selection controls.

Operational notes:

- Real searches can take 30-120 seconds. The sample is instant.
- Overture coverage and email availability vary by market.
- Lead Engine 1.4.1 needs two compatibility fixes for current Overture data: strip `# nosec` SQL
  comments and map `categories.primary` to `taxonomy.primary`. Both live in
  `backend/app/services/discovery.py`.
- Do not auto-import every result. The review/select step protects the pipeline from junk.

WhatsApp is intentionally not built. Without a WhatsApp Business account/API access, click-to-chat
links would be the only honest option, and they are not worth the scope right now. Do not scrape
WhatsApp.

### 6.7 Reels and trend research

Realistic options:

- **YouTube Data API:** real search for Shorts/trending videos by niche. Free quota.
- **Instagram Graph API:** real data only for Instagram Business/Creator accounts the user owns.
  It does not provide arbitrary trending-reel search.
- **Manual URL/transcript input:** paste a reel URL or transcript; fetch public metadata where
  possible; analyze hook, pacing, structure, CTA, and generate a script.
- **Paid third-party trend APIs:** possible later, but not free and not reliable to promise today.

The safe product promise is: "Analyze the reels you provide and generate scripts from real inputs."
Do not promise "scrape all trending Instagram reels" without a compliant data source.

### 6.8 Tavily research

Tavily is the live research source. The key can be saved in the setup wizard or Integrations page
and is encrypted per organization. When configured, campaign research adds Tavily results as cited
sources. Without a key, research keeps the existing live page fetch and labelled fallback.

Free limits: about 1,000 credits/month; students can apply for 4,000 credits/month for four months.
Keyless mode exists but is rate-limited; do not rely on it for demos.

### 6.9 NVIDIA Build and per-task models

NVIDIA Build exposes an OpenAI-compatible API. Save it in the LLM integration:

```text
Base URL: https://integrate.api.nvidia.com/v1
API key:  nvapi-...
Default model: any model ID from build.nvidia.com
```

Optional per-task overrides:

| Task | Field |
|---|---|
| Research | `research_model` |
| Strategy | `strategy_model` |
| Copy | `copy_model` |
| Video script | `script_model` |
| Agent chat | `chat_model` |

Blank task fields fall back to the default model. Agent chat also honors `Agent.model` when set.
The workflow and agent chat now load the encrypted org config; previously only environment settings
were used. Failures fall back to the deterministic demo provider, and all output remains labelled.

Use this to put a stronger reasoning model on research/strategy and a cheaper/faster model on copy,
scripts, and chat. Keep prompts and schemas task-specific; do not assume every NVIDIA model supports
the same JSON mode or context length.

## 7. MCP servers

### 7.1 What MCP is

The Model Context Protocol (MCP) is an open protocol for connecting AI applications to tools and
data. It standardizes how an AI host discovers and calls capabilities exposed by an MCP server.

Core pieces:

- **Host:** the AI application, such as an IDE, desktop assistant, or our agent runtime.
- **Client:** the connection inside the host that talks to one server.
- **Server:** a process that exposes tools, resources, and prompts.
- **Transport:** local `stdio` or remote HTTP.
- **Messages:** JSON-RPC requests and responses.

An MCP server can expose:

- **Tools:** actions with typed inputs, such as `create_lead` or `schedule_meeting`.
- **Resources:** readable data, such as a brand profile or campaign report.
- **Prompts:** reusable prompt templates.

MCP is not a lead database and not an OAuth replacement. It is an interoperability layer. Google
OAuth is still required for Gmail/Calendar. MCP is how an agent calls our tools safely.

### 7.2 How we would use MCP

Option A: expose our platform as an MCP server.

```text
Claude Desktop / IDE / our agent
        -> MCP client
        -> Growth OS MCP server
        -> authenticated REST/service layer
        -> PostgreSQL/SQLite + Gmail + Calendar
```

Example tools:

| Tool | Purpose |
|---|---|
| `search_leads` | Query by stage, score, source, or text |
| `get_lead` | Read one lead with score reasons |
| `create_lead` | Add an inbound or manual lead |
| `update_lead_stage` | Move a lead through the pipeline |
| `create_reminder` | Schedule a follow-up |
| `send_reminder` | Send through Gmail or return a fallback |
| `schedule_meeting` | Create a calendar event and update the lead |
| `get_dashboard` | Return KPIs and pipeline counts |
| `analyze_reel` | Analyze a URL/transcript and generate a script |

Option B: consume existing MCP servers.

- A Google Calendar/Gmail MCP server could provide calendar and email tools.
- A filesystem or database MCP server could provide local resources.
- Our agent would connect to these servers through an MCP client.

For an interview, Option A is the stronger story: we designed a small, typed, auditable tool
surface for our own domain and can plug it into any MCP-compatible host.

### 7.3 MCP security requirements

- Authenticate every tool call with a user/org-scoped token.
- Enforce tenancy inside the tool, not only in the UI.
- Give each tool the minimum scope it needs.
- Require human approval for destructive or outbound actions.
- Record every tool call in the audit log.
- Rate-limit sends and writes.
- Never pass refresh tokens, API keys, or raw credentials to the model.
- Validate and bound all tool inputs.
- Return errors that do not leak internal secrets.

### 7.4 How to explain MCP in an interview

> "MCP is a standard interface between an AI host and tools. I separated agent reasoning from tool
> execution. Our MCP server exposes typed tools like `search_leads`, `create_reminder`, and
> `schedule_meeting`; every call is authenticated, org-scoped, and audited. That means the same
> tools can be used by our web app, an IDE, or another MCP-compatible assistant without giving the
> model direct database or credential access."

This is a strong answer because it shows architecture, security, and reuse.

## 8. Recommended roadmap

### Phase 1: Finished foundations

- Post-login API-key setup wizard with demo-skip.
- Hosted public lead form, public brand info, inbound notes, dedupe, honeypot, and scoring.
- Encrypted per-org Tavily, Google, and OpenAI-compatible settings.
- Tavily citations in campaign research.
- Google OAuth connect/callback/refresh and connection status.
- Lead Engine live discovery, offline sample, review, and selective import.
- Duplicate protection by `external_id` for no-email leads.

### Phase 2: Real inbound loop (highest priority)

- Embeddable snippet for the hosted public form.
- UTM capture, consent metadata, and per-IP rate limiting.
- `.xlsx` import/export.
- Lead notes, deal value, and next follow-up.
- In-app reminders and due queue.
- `.ics` and Google Calendar template links.
- Gmail `mailto:` fallback.
- Update Dashboard with real meetings and revenue.

### Phase 3: Gmail and Calendar actions

- Gmail send and Calendar event creation using the existing OAuth token.
- Reminder delivery status and meeting sync.
- Meeting outcomes: scheduled, held, no-show, won, lost.
- Token revocation and reconnect flow.
- Keep `.ics` and `mailto:` as fallbacks.

### Phase 4: Creative studio

- Keep image generation.
- Extend the existing script writer with optional reel URL/transcript input and script lengths.
- Use research and brand voice more deeply.
- Keep the explicit "script only" label; do not add video generation.
- No WhatsApp module. Revisit only if a Business account is available.

### Phase 5: MCP

- Build a Python MCP server around the real service layer.
- Or consume Lead Engine's existing MCP server as the first external tool.
- Add auth, tenancy, audit, and approval gates.
- Connect it to Claude Desktop or our agent runtime.
- Keep OAuth/tool execution outside the model.

### Phase 6: Production hardening

- PostgreSQL and migrations.
- Background queue/scheduler for reminders and Lead Engine runs.
- Redis or a job runner.
- Object storage for media.
- Rate limiting and abuse protection.
- Structured logs and metrics.
- OAuth token rotation and revocation.
- Role-based permissions and team invites.

## 9. Interview preparation

### 9.1 Two-minute story

> "I built a multi-tenant AI growth-operations platform. It started with the campaign workflow:
> research with sources, strategy, creatives, approval, lead scoring, and a dashboard. I used a demo
> LLM provider with deterministic fixtures so the system was testable and free, with fallbacks to
> Ollama or any OpenAI-compatible endpoint. It has JWT auth, org-scoped data, 50 backend tests, and a
> typed React frontend.
>
> I then made the core integrations real. After login, users save their own keys in a setup wizard;
> secrets are encrypted per organization and masked in API responses. Tavily adds live cited
> research. Google OAuth connects Gmail and Calendar with encrypted refresh tokens. Lead Engine
> searches free open data for local businesses with weak websites, and users review and selectively
> import those leads with duplicate protection.
>
> The inbound loop now starts with a hosted public lead form that scores and dedupes leads into the
> pipeline. The remaining work is Excel round-trip, Gmail send, Calendar events, and a reminder
> scheduler. I deliberately dropped WhatsApp and video generation because they need accounts or paid
> capacity and do not prove the core product.
>
> I also separated the agent tool layer using MCP. Lead Engine already exposes an MCP server, and the
> app can expose typed tools like `create_reminder` and `schedule_meeting` with auth and audit."

### 9.2 Likely questions

**Why did you simulate first?**
To make the workflow deterministic, free, testable, and demoable without paid keys. Every simulated
artifact is labelled, and provider fallback is explicit.

**What is actually real?**
Auth, tenancy, database persistence, the workflow engine, tests, lead scoring, campaign approval,
activity logging, UI, encrypted integration settings, Tavily research, Google OAuth connection and
token refresh, and Lead Engine local-business discovery/import. Campaign metrics, Gmail sending,
Calendar events, and default text are still simulated or not built.

**Why SQLite?**
Single-process demo, zero setup, easy reset. Production would use PostgreSQL with migrations.

**Why JWT claims for tenancy?**
Every query can be scoped by `org_id`; cross-tenant IDs return 404. It is simple and testable.

**What was hard?**
Keeping tenant boundaries consistent, handling duplicate approvals, normalizing lead emails,
provider fallback, and deterministic tests around background workflows.

**How would you scale?**
Postgres, a queue, object storage, a scheduler for reminders, rate limits, OAuth token encryption,
observability, and background workers.

**How does MCP fit?**
It standardizes tool access for agents. It does not replace auth or OAuth; it is an interface layer
with typed tools and audit boundaries.

**What would you do next?**
Ship Excel export, Gmail send, Calendar events, reminders, and meeting outcomes. Then add the
embeddable form snippet, extend the video-script writer with reel input, and add an MCP server. Do not
add WhatsApp without a Business account.

## 10. Open decisions

- Google OAuth client credentials are not saved yet; create a Google Cloud OAuth client and add the
  redirect URI from section 6.1.
- Tavily key: create a free account and save the key in the setup wizard.
- Is the lead form hosted by us or embedded in an existing website?
- Which sender identity/domain should Gmail use?
- Does the Instagram account have Business/Creator access?
- Should reminders be sent by a local scheduler or an external cron/job runner?
- What is the first real pipeline definition: leads -> meetings -> revenue, or leads -> demos ->
  proposals?
- Should Lead Engine be invoked through its Python API (current), its CLI, or its MCP server?

## 11. Run and verify

Backend:

```powershell
cd backend
.\.venv\Scripts\python.exe -m app.seed --reset
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

Frontend:

```powershell
cd frontend
npm.cmd run dev
```

Checks:

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -q

cd ..\frontend
npm.cmd run build
```

Demo login: `demo@svc.local` / `demo1234`

## 12. File map

```text
backend/
  app/
    api/               auth, orgs, brands, tasks, campaigns, leads, integrations, discovery
    services/          research, integrations, discovery, strategy, creative, workflow, scoring
    services/llm/      demo, Ollama, OpenAI-compatible providers and fallback
    models.py          SQLAlchemy schema, including encrypted integrations
    seed.py            demo reset and seed
  tests/               pytest suite, integration tests, discovery tests, lead fixtures

frontend/
  src/
    pages/             Command Center, Campaign, Leads, Discover, Dashboard, Agents, Activity,
                       Integrations, Setup, Login
    components/        layout, IntegrationEditor, timeline, score bar, source list, chat drawer
    setup.ts           post-login setup state
    api.ts             fetch wrapper with bearer token
    styles.css         design system

docs/
  superpowers/plans/   implementation plan
  PROJECT_STATUS_AND_ROADMAP.md
```

## 13. Next concrete action

Build Phase 2 in this order:

1. `.xlsx` export and import.
2. Reminders and due queue.
3. `.ics` and Google Calendar template links.
4. Gmail `mailto:` fallback.
5. Meeting outcomes and dashboard updates.
6. Embeddable form snippet and UTM/consent capture.

In parallel, have the user create a Google Cloud OAuth client and a free Tavily key, then verify the
real integrations from the setup wizard. Keep the Lead Engine compatibility shim until upstream
fixes its Overture SQL.
