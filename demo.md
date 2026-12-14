# Six-minute demo checklist

This maps the ten PRD acceptance criteria to concrete UI actions and expected results. The full
path takes about six minutes. Reset first if you want a clean dataset.

## Before you start

From `backend`:

```powershell
.\.venv\Scripts\python.exe -m app.seed --reset
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

From `frontend` in a second terminal:

```powershell
npm.cmd run dev
```

Open `http://localhost:5173` and sign in with `demo@svc.local` / `demo1234`.

The sidebar always shows a `Simulated data` badge. Keep it visible: it is the honest-data marker
for the whole demo.

## The ten-step path

### 1. Organization, workspace, and brand exist

**UI:** After login, look at the sidebar and Command Center.

- Sidebar shows `Northstar Agency` / `Growth Lab`.
- The brand selector shows `Stripe`.
- The seed creates these records. A new tenant can be created through `POST /api/orgs`,
  `POST /api/workspaces`, and `POST /api/brands`; the demo uses the seeded tenant for speed.

**Expected:** The workspace is ready without setup, and every query is scoped to the organization.

### 2. Provide a business URL and objective

**UI:** On Command Center, keep the brand as Stripe, keep `https://stripe.com`, and enter:

```text
Launch a Q4 campaign for Stripe billing to startup CFOs
```

Click **Run growth workflow**.

**Expected:** A task appears immediately with status `queued`, then a live event timeline starts
filling in. The request returns before the workflow finishes.

### 3. Receive cited research

**UI:** Watch the timeline until `Research report ready` appears.

- Open the event steps; the research artifact is attached.
- After the campaign draft exists, open **Sources & Evidence**.

**Expected:** A business summary, ICP, competitors, audiences, trends, and a source list with URLs.
If the live fetch failed, the research artifact and the source section carry a `Simulated` badge.

### 4. Generate strategy from the research

**UI:** Wait for `Strategy ready`, then click **Open campaign review** and stay on **Strategy**.

**Expected:** Audiences, messaging, platforms, KPIs, a budget split, at least three concepts, and
experiments. A `Simulated` badge appears when the demo provider produced the strategy.

### 5. Generate multiple creative variants

**UI:** Open the **Creatives** tab.

**Expected:** Three copy variants, three image concepts, and one video script. Each card shows its
variant label, CTA, provider, and a `Simulated` badge when it is a fallback or fixture. Images are
Pollinations or local SVG fallbacks. The script has hook, beats, shot list, and captions; it is
labelled "Script only. No video is generated."

### 6. Review and approve or reject

**UI:** Open **Approval**, optionally enter a comment, then click **Approve campaign**.

**Expected:** The campaign status changes from `draft` to `approved`. The buttons disappear because
approval is one-way. A second approve attempt from the API returns `409`, which prevents duplicate
approval events.

To show rejection instead, reset and run a second draft, then use **Reject campaign**. A rejected
campaign cannot be approved later.

### 7. Store the approved campaign

**UI:** Reload the campaign page.

**Expected:** The approved status, approval comment, and creative assets persist. The campaign is a
database row, not client-only state.

### 8. Capture a lead and see a score with reasons

**UI:** Open **Leads**.

- Use the file picker to import `backend/tests/fixtures/leads.csv`.
- Or add a lead manually with name, email, and company.

**Expected:** The import reports imported rows, duplicate rows, and invalid rows. The table shows a
0-100 score bar and reason chips such as company size, seniority, engagement, phone, and budget
signal. Re-importing the same email is reported as a duplicate.

**UI:** Change a lead stage with the dropdown. Click **Review**, set a score, add feedback, and save.

**Expected:** The stage persists, the score changes, and a `Manual` badge plus a manual-override
reason appear.

### 8a. Capture a lead through the public form

**UI:** On **Leads**, click **Copy link** in the public-form note, open it in a new tab, submit a
name, email, and message.

**Expected:** The form succeeds without login. Back on **Leads**, the new lead appears with source
`website`, a 0-100 score, and the message shown below the company. Submitting the same email again
returns success but does not create a second lead.

### 9. View campaign and lead information on a dashboard

**UI:** Open **Dashboard**.

**Expected:** KPI cards for impressions, clicks, spend, CTR, leads, qualified leads, meetings,
conversions, and revenue. Campaign spend/leads bars, score distribution, campaign rows, and lead
stage bars all reflect the workspace. The `Simulated metrics` badge is visible because approval
seeds synthetic metrics.

### 10. Inspect agent actions and decisions

**UI:** Open **Agents**.

- Chat with **Growth CFO** and ask: `What is our CPL, CAC, and payback?`
- Ask the Command Center supervisor: `@Competitor Analyst compare Stripe vs Adyen`.
- Create a custom agent, disable it, then delete it.

**Expected:** The Growth CFO answers with workspace numbers, formulas, and assumptions. The
Competitor Analyst routes by mention and returns a short brief. Chat cards show tool chips when
tools are used. Custom agents can be created, edited, enabled/disabled, and deleted; built-in agents
cannot be deleted.

**UI:** Open **Activity**.

**Expected:** Newest-first audit rows for campaign approval and workflow steps. Simulated task
events and seeded actions carry a `Simulated` badge.

## Final checks

- `npm.cmd run build` succeeds from `frontend`.
- `.\.venv\Scripts\python.exe -m pytest -q` succeeds from `backend`.
- Git status contains no `.env`, database, media, `node_modules`, or `dist` files.

## What is intentionally fake

- Campaign metrics after approval are synthetic.
- Demo text comes from local fixtures unless Ollama/OpenAI-compatible is configured.
- Images may be SVG fallbacks.
- Video scripts are text only; no video is generated.
- Lead scoring is a local heuristic model, not trained on real conversions.
- No ad platform is actually published to.
