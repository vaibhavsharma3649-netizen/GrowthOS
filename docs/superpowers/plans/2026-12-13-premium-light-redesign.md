# Growth OS Premium Light Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Apply a unified premium light theme and calmer visual hierarchy across the existing Growth OS frontend without changing routes, navigation labels, product structure, or backend behavior.

**Architecture:** Add one semantic CSS token layer, migrate the shared shell and components, refine each existing page in place, replace hardcoded chart/inline colours, and make only light-theme surface changes to the Agent Workspace. Preserve all existing components, APIs, routes, and interactions.

**Tech Stack:** React 18, TypeScript, Vite 6, React Router 6, Recharts 2, plain CSS.

**Spec:** `docs/superpowers/specs/2026-12-13-premium-light-theme-design.md`

## Global Constraints

- Preserve every existing route and navigation label exactly.
- Routes: `/login`, `/f/:brandId`, `/agents`, `/agents/:agentId`, `/`, `/setup`, `/campaigns/:id`, `/leads`, `/discover`, `/dashboard`, `/agents/manage`, `/activity`, `/integrations`.
- Sidebar labels: Command Center, Leads, Lead Engine, Dashboard, Agents, Activity, Integrations.
- Do not add, remove, merge, split, or rename pages, routes, or navigation items.
- Do not change backend APIs, auth, workflow execution, agent architecture, API contracts, business logic, or data fetching.
- Do not replace live data with mock data.
- Preserve every existing mascot asset, GIF, state image, and portrait.
- Do not add new dependencies, icon libraries, or animation libraries.
- Use the light palette from the spec; emerald sparingly, indigo for primary/AI, blue for active/links, lavender rarely.
- Preserve responsive behaviour at 1440, 1366, 1024, 768, and 390px.
- Normal text must meet WCAG AA contrast. `--muted` is not for meaningful text.
- Respect `prefers-reduced-motion`.
- Do not commit unless the user explicitly requests it.

## Review Focus

- **Text contrast on light surfaces:** small labels, placeholders, badges, status chips, table headers, and `.muted` text must remain readable; the owning tests are in Tasks 1 and 3.
- **Agent status truthfulness:** mascot states, status colours, and workflow labels must continue to come from real task events; the owning test is in Task 10.
- **Responsive overflow:** tables, long agent names, workflow panels, and the Agent Workspace must not overflow at 768px or 390px; the owning test is in Task 10 and Task 12.
- **Navigation and route preservation:** every label and destination must match the audit; the owning test is in Task 12.
- **Dark-theme leftovers:** hover, focus, disabled, empty, error, drawer, chart, and scrollbar states must not retain dark backgrounds or white text; the owning test is in Task 12.

---

## File Structure

- `frontend/src/styles.css` — semantic tokens, shell, shared components, page styles, responsive rules.
- `frontend/src/agent-workspace.css` — light overrides for the existing workspace layout.
- `frontend/src/agentWorkspace.ts` — agent identity accent values only.
- `frontend/src/pages/Dashboard.tsx` — chart colours and tooltip styling.
- `frontend/src/pages/Agents.tsx` — remove inline green tool-chip override.
- `frontend/index.html` — light browser theme colour and font loading.
- `frontend/src/components/*` — only if a component contains hardcoded dark/green styling; public interfaces stay unchanged.
- No backend files. No route or navigation changes.

---

### Task 1: Design Tokens, Global Base, and Fonts

**Files:**
- Modify: `frontend/src/styles.css`
- Modify: `frontend/index.html`

**Interfaces:**
- Consumes: none.
- Produces: semantic tokens `--app-bg`, `--sidebar-bg`, `--surface`, `--surface-secondary`, `--surface-elevated`, `--surface-hover`, `--border`, `--border-soft`, `--text`, `--text-secondary`, `--text-tertiary`, `--muted`, `--disabled`, `--indigo`, `--indigo-hover`, `--indigo-soft`, `--blue`, `--blue-soft`, `--emerald`, `--emerald-soft`, `--emerald-muted`, `--lavender`, `--lavender-soft`, status tokens, text-safe status tokens, radius, shadow, spacing, transition tokens.

- [ ] **Step 1: Capture the current light-theme baseline**

Run the frontend and capture the existing `/` and `/agents` pages at 1440px for comparison. Record that the current UI is dark and that `body` has a dark background.

- [ ] **Step 2: Add the token layer**

Replace the current `:root` block in `styles.css` with the spec's light tokens. Add legacy aliases: `--bg`, `--bg-soft`, `--panel`, `--panel-2`, `--accent`, `--accent-2`, `--green`, `--yellow`, `--red` map to the new tokens. Add `--link`, `--working-text`, `--completed-text`, `--waiting-text`, `--approval-text`, `--failed-text`, `--idle-text`, `--radius-sm`, `--radius-md`, `--radius-lg`, `--shadow-card`, `--shadow-popover`, and spacing tokens.

Set `font-family: "Inter", "Segoe UI", system-ui, -apple-system, sans-serif` and `color-scheme: light`.

- [ ] **Step 3: Update global base styles**

In `styles.css`, update `body` to use `--app-bg` and `--text`. Remove the green radial background. Set the scrollbar thumb to `#cbd5e1`, selection to indigo-soft with `--text`, and `:focus-visible` to an indigo outline. Set heading families to Inter; keep JetBrains Mono for `code`.

- [ ] **Step 4: Update document metadata and font loading**

In `index.html`, change `meta name="theme-color"` to `#f8fafc`. Remove Plus Jakarta Sans from the Google Fonts URL; keep Inter and JetBrains Mono.

- [ ] **Step 5: Verify contrast tokens**

Check the key pairs against the intended surfaces: `--text` on `--surface`, `--text-secondary` on `--surface`, `--link` on `--surface`, and each `*-text` status token on `--surface`. Expected: normal text ratios at least 4.5:1; large headings at least 3:1. Adjust only the text-safe variant if a token fails; do not change supplied base hues used for dots/tints.

- [ ] **Step 6: Build**

Run: `npm.cmd run build`
Expected: TypeScript and Vite build pass.

---

### Task 2: Shell, Sidebar, Navigation, and Page Rhythm

**Files:**
- Modify: `frontend/src/styles.css`
- Do not modify: `frontend/src/components/Layout.tsx` navigation labels or destinations.

**Interfaces:**
- Consumes: tokens from Task 1.
- Produces: light `.shell`, `.sidebar`, `.brand-block`, `.brand-mark`, `.nav`, `.nav-link`, `.sidebar-foot`, `.user-card`, `.avatar`, `.main`, `.page`, `.page-head` styles.

- [ ] **Step 1: Capture the current shell**

Screenshot `/` at 1440px and 1024px. Confirm the current sidebar width, nav labels, and active state.

- [ ] **Step 2: Restyle the sidebar**

Set `.shell` columns to `252px minmax(0, 1fr)`. Set `.sidebar` background to `--sidebar-bg`, border-right to `--border`, and padding to `24px 16px`. Set `.brand-mark` to an indigo/blue gradient with white text. Set `.brand-name` to `--text` and `.brand-sub` to `--text-tertiary`.

- [ ] **Step 3: Refine navigation**

Set `.nav-link` to 13.5px, 10px 12px padding, and 4px group gap. Hover uses `--surface-hover`. Active uses `--indigo-soft`, `--indigo`, and a thin indigo indicator. Do not add icons or change link text.

- [ ] **Step 4: Refine the user card and page rhythm**

Set `.user-card` to `--surface` with `--border`. Set `.avatar` to indigo-soft with indigo text. Set `.main` to `max-width: 1400px`, `padding: 40px clamp(24px, 3vw, 48px) 64px`. Set `.page` gap to 28px and `.page-head` alignment/spacing so headings and actions breathe.

- [ ] **Step 5: Verify navigation preservation and build**

Confirm all seven sidebar labels and destinations are unchanged. Run `npm.cmd run build`. Expected: pass.

---

### Task 3: Shared Primitives — Buttons, Inputs, Badges, Chips, Tabs, Feedback

**Files:**
- Modify: `frontend/src/styles.css`

**Interfaces:**
- Consumes: tokens from Task 1.
- Produces: light styles for `.button`, `.button.primary`, `.button.ghost`, `.button.success`, `.button.danger`, `.button.small`, `.field`, `input`, `select`, `textarea`, `.badge` variants, `.chip`, `.tabs`, `.tab`, `.link`, `.error-box`, `.success-box`, `.notice`, `.callout`, `.empty`, `.spinner`.

- [ ] **Step 1: Capture current form-heavy screens**

Screenshot `/leads` and `/integrations` at 1440px. Note current dark inputs, green primary buttons, and badge contrast.

- [ ] **Step 2: Restyle buttons and links**

Set primary buttons to indigo with white text and darker indigo hover. Set secondary/ghost to white with `--border`. Set success to emerald with dark readable text. Set danger to a soft red surface with red text. Set `.link` to `--link` and underline on hover. Keep all button classes and sizes.

- [ ] **Step 3: Restyle inputs and focus**

Set inputs/selects/textareas to white background, `--border`, `--text`, and 40px minimum height. Placeholder uses `--text-tertiary`. Focus uses indigo border and `0 0 0 3px` translucent indigo ring. Keep textarea resize behaviour and file input styling light.

- [ ] **Step 4: Restyle badges, chips, tabs, and feedback**

Badges use soft tinted backgrounds with text-safe status tokens. Chips use `--surface-secondary` and indigo active state. Tabs use `--border` and indigo active underline. Error/success/notice/callout/empty use light tinted surfaces with readable text. Spinner uses indigo top border.

- [ ] **Step 5: Verify contrast and build**

Check badge/status text, placeholders, and `.muted` text against white. Expected: readable AA text. Run `npm.cmd run build`. Expected: pass.

---

### Task 4: Shared Surfaces — Panels, Cards, Tables, KPI, Timeline, Data Lists

**Files:**
- Modify: `frontend/src/styles.css`

**Interfaces:**
- Consumes: tokens from Task 1 and primitives from Task 3.
- Produces: light styles for `.panel`, `.panel.tight`, `.panel-head`, `.card`, tables, `.kpi`, `.timeline`, `.event`, `.dot`, `.tag`, `.source`, `.reason`, `.scorebar`, `.bar-list`, `.bar-track`, `.activity`.

- [ ] **Step 1: Capture current data-heavy screens**

Screenshot `/dashboard`, `/activity`, and `/campaigns/:id` at 1440px.

- [ ] **Step 2: Restyle surfaces**

Set `.panel` and `.card` to white, `--border`, 12–14px radius, and `--shadow-card`. Nested cards use `--surface-secondary`. Panel padding is 24px; card padding is 16–18px. Remove heavy shadows and gradients.

- [ ] **Step 3: Restyle tables**

Table header background `--surface-secondary`, text `--text-tertiary`, 12.5–13px body text, 12px 14px cell padding, and `--border-soft` row separators. Hover uses `--surface-hover`. Keep `.table-wrap` horizontal containment.

- [ ] **Step 4: Restyle KPI, timeline, score, and list surfaces**

KPI cards use white, `--border`, 18px padding, 11px label, and 26–28px value. Timeline dots use blue/emerald/red status colours. Tags use `--surface-secondary`. Source cards use white on secondary. Score and bar tracks use `--border` with emerald fill. Activity rows get more padding and readable timestamps.

- [ ] **Step 5: Build and screenshot**

Run `npm.cmd run build`. Capture the three screens again. Expected: light surfaces, readable tables, no dark panels.

---

### Task 5: Command Center, Setup, and Activity Presentation

**Files:**
- Modify: `frontend/src/styles.css`
- Do not change page structure or form behavior.

**Interfaces:**
- Consumes: tokens and shared styles from Tasks 1–4.
- Produces: refined `.page` presentation for `/`, `/setup`, `/activity`.

- [ ] **Step 1: Capture current pages**

Screenshot `/`, `/setup`, and `/activity` at 1440px.

- [ ] **Step 2: Refine Command Center**

Increase form spacing, make the primary “Run growth workflow” button visually dominant, calm the example chips, and ensure the “Ask an agent” panel remains secondary. Keep both forms, all fields, examples, and timeline behaviour unchanged.

- [ ] **Step 3: Refine Setup**

Keep `/setup` inside the shell. Use light panels, a restrained callout, clear primary/secondary actions, and consistent form spacing.

- [ ] **Step 4: Refine Activity**

Increase row height and spacing, clarify timestamp/action/actor hierarchy, and keep the existing simulated badge behaviour.

- [ ] **Step 5: Build and verify routes**

Run `npm.cmd run build`. Confirm the three routes still render with the same content and actions.

---

### Task 6: Leads and Lead Engine Presentation

**Files:**
- Modify: `frontend/src/styles.css`
- Do not change API calls, table columns, filters, or form behavior.

**Interfaces:**
- Consumes: tokens and shared styles from Tasks 1–4.
- Produces: refined `/leads` and `/discover` presentation.

- [ ] **Step 1: Capture current pages**

Screenshot `/leads` and `/discover` at 1440px.

- [ ] **Step 2: Refine Leads**

Improve import/capture/review panel hierarchy, field spacing, score presentation, and table legibility. Keep the public-link control, CSV import, add-lead form, manual override, and stage selector unchanged.

- [ ] **Step 3: Refine Lead Engine**

Increase form spacing, clarify the results header, and improve discovery table readability. Keep “Find real leads”, “Try offline sample”, selection, and import actions unchanged.

- [ ] **Step 4: Build and verify**

Run `npm.cmd run build`. Confirm both routes and all forms still submit.

---

### Task 7: Dashboard Charts and Metrics

**Files:**
- Modify: `frontend/src/pages/Dashboard.tsx`
- Modify: `frontend/src/styles.css` if chart containers need tokens.

**Interfaces:**
- Consumes: tokens from Task 1.
- Produces: light Recharts colours for grids, axes, tooltips, spend/leads bars, score distribution, and KPI presentation.

- [ ] **Step 1: Capture current Dashboard**

Screenshot `/dashboard` at 1440px. Record current dark chart grid and green bars.

- [ ] **Step 2: Replace hardcoded chart colours**

Use `var(--border)` for grid lines, `var(--text-tertiary)` for ticks, `var(--emerald)` for primary positive bars, `var(--indigo)` for comparison bars, and white tooltip surfaces with `--border` and `--shadow-popover`. Keep chart data and dimensions unchanged.

- [ ] **Step 3: Refine KPI and chart hierarchy**

Ensure the KPI grid wraps at comfortable widths instead of compressing nine cards. Keep all metrics and the brand selector.

- [ ] **Step 4: Build and screenshot**

Run `npm.cmd run build`. Capture `/dashboard`. Expected: light charts, readable labels, no dark tooltip.

---

### Task 8: Campaigns, Agents, Chat Drawer, and Integrations

**Files:**
- Modify: `frontend/src/styles.css`
- Modify: `frontend/src/pages/Agents.tsx`
- Do not change API calls or component props.

**Interfaces:**
- Consumes: tokens and shared styles from Tasks 1–4.
- Produces: light styling for campaign review, agent cards, chat drawer, and integration cards.

- [ ] **Step 1: Capture current pages**

Screenshot `/campaigns/:id`, `/agents/manage`, and `/integrations` at 1440px.

- [ ] **Step 2: Refine campaign review**

Use light tabs, white content panels, readable creative cards, clear approval actions, and generous image/copy spacing. Keep all tabs and approve/reject behaviour.

- [ ] **Step 3: Refine agent management and chat**

Set agent cards to white with `--border`, refine badges and toggles, and make the chat drawer light with readable bubbles and tool chips. In `Agents.tsx`, remove the inline green `borderColor`/`color` override on selected tool chips and rely on `.chip.active`.

- [ ] **Step 4: Refine integrations**

Set integration cards to white, clarify connected/disconnected badges, improve field spacing, and keep save/test/connect/remove actions unchanged. Use restrained provider monograms only if no icon asset exists; do not add external logos.

- [ ] **Step 5: Build and verify**

Run `npm.cmd run build`. Confirm campaign tabs, agent create/edit/chat, and integration actions still work.

---

### Task 9: Login, Public Lead Form, and Auth Screens

**Files:**
- Modify: `frontend/src/styles.css`
- Do not change auth logic or public form fields.

**Interfaces:**
- Consumes: tokens and primitives from Tasks 1–3.
- Produces: light `.login-screen`, `.login-card`, `.login-glow`, `.public-shell`, `.public-panel`.

- [ ] **Step 1: Capture current auth screens**

Screenshot `/login` and `/f/:brandId` at 1440px and 390px.

- [ ] **Step 2: Restyle auth screens**

Set the login and public backgrounds to `--app-bg`. Use white cards, `--border`, and `--shadow-card`. Replace the green glow with a very subtle indigo/lavender radial or remove it. Keep demo credentials and all fields.

- [ ] **Step 3: Verify public form**

Confirm the public form still loads without auth, submits, resets, and shows the success state.

- [ ] **Step 4: Build and screenshot**

Run `npm.cmd run build`. Capture both screens at desktop and mobile.

---

### Task 10: Agent Workspace — Minimal Light Theme Only

**Files:**
- Modify: `frontend/src/agent-workspace.css`
- Modify: `frontend/src/agentWorkspace.ts`
- Do not change `AgentWorkspace.tsx` layout, section order, GIF usage, mascot sizes, conversation logic, or task polling.

**Interfaces:**
- Consumes: tokens from Task 1.
- Produces: light `.agent-workspace` overrides and updated identity accent hex values.

- [ ] **Step 1: Capture current Agent Workspace**

Screenshot `/agents` at 1440px, 900px, and 480px. Confirm the current mascot hero, three-pane layout, and right context are already acceptable and must not be redesigned.

- [ ] **Step 2: Map workspace tokens**

In `.agent-workspace`, set `--aw-bg: var(--app-bg)`, `--aw-panel: var(--surface)`, `--aw-panel-2: var(--surface-secondary)`, `--aw-panel-3: var(--surface-hover)`, `--aw-border: var(--border)`, `--aw-border-soft: var(--border-soft)`, `--aw-text: var(--text)`, `--aw-muted: var(--text-secondary)`, `--aw-faint: var(--text-tertiary)`, `--aw-blue: var(--blue)`, `--aw-violet: var(--lavender)`, `--aw-indigo: var(--indigo)`, `--aw-green: var(--emerald)`, `--aw-amber: var(--waiting)`, `--aw-red: var(--failed)`.

- [ ] **Step 3: Apply minimal light-theme overrides**

Restyle only surfaces, borders, text, status pills, message bubbles, composer, roster selection, right context cards, and mobile overlays. Keep the GIF hero, mascot sizes, section order, and layout intact. Remove `rgba(255,255,255,...)` dark-theme assumptions from those areas. Keep identity colours as small accents, not full surfaces.

- [ ] **Step 4: Update identity accent values**

In `agentWorkspace.ts`, set the accent values to the spec table. Do not add a new identity layer or change agent keys, names, statuses, or workflow mapping.

- [ ] **Step 5: Verify real status behaviour and build**

Run `npm.cmd run build`. Start a workflow and confirm roster/status labels still change only from real task events. Capture desktop, tablet, and mobile screenshots. Expected: light surfaces, unchanged layout, readable status text.

---

### Task 11: Theme Cleanup and Dark-Value Sweep

**Files:**
- Modify: `frontend/src/styles.css`
- Modify: `frontend/src/agent-workspace.css`
- Modify: `frontend/src/pages/Dashboard.tsx`
- Modify: `frontend/src/pages/Agents.tsx`

**Interfaces:**
- Consumes: all prior tasks.
- Produces: removal of leftover dark-theme and green-accent values.

- [ ] **Step 1: Search for leftover dark values**

Run a search for `#09090b`, `#0c0c0e`, `#111113`, `#18181b`, `rgba(255, 255, 255`, `#10b981`, `#34d399`, `#6ee7b7`, `#04110c`, and `rgba(16, 185, 129`.

- [ ] **Step 2: Replace or justify each match**

Replace dark backgrounds, white-on-dark text assumptions, and old green accents with the light tokens. Keep black/dark only for mascot artwork, code previews, or clearly justified contrast details. Remove the inline green override in `Agents.tsx` if not already removed.

- [ ] **Step 3: Recheck status and identity colours**

Confirm completed/success uses emerald, working uses blue, waiting uses amber, approval uses orange, failed uses red, idle uses slate, and agent identity colours remain accents only.

- [ ] **Step 4: Build**

Run: `npm.cmd run build`
Expected: pass.

---

### Task 12: Responsive QA, Route Regression, and Final Verification

**Files:**
- No product files unless a regression is found.
- Verify all existing pages and components.

**Interfaces:**
- Consumes: completed redesign.
- Produces: verified visual and functional state.

- [ ] **Step 1: Run the production build**

Run: `npm.cmd run build`
Expected: TypeScript and Vite pass; only the existing chunk-size warning remains.

- [ ] **Step 2: Capture responsive screenshots**

Capture every page at 1440, 1366, 1024, 768, and 390px. Check:
- No horizontal overflow.
- Tables remain readable.
- Agent Workspace panels/overlays work.
- Composer and forms remain usable.
- Mascots are not stretched or blurry.
- Headings and body text do not collide.

- [ ] **Step 3: Verify route and navigation preservation**

Confirm these routes and labels are unchanged:
- `/` Command Center
- `/leads` Leads
- `/discover` Lead Engine
- `/dashboard` Dashboard
- `/agents` Agent Workspace
- `/agents/manage` Agents
- `/activity` Activity
- `/integrations` Integrations
- `/login`, `/setup`, `/campaigns/:id`, `/f/:brandId`

- [ ] **Step 4: Run functional regression checks**

Verify:
- Login and logout.
- Setup skip/continue.
- Command Center workflow start and agent message.
- Leads import, add, stage change, and score override.
- Lead Engine sample and import.
- Dashboard brand switch.
- Agents create, edit, enable/disable, chat.
- Integrations save/test/connect/disconnect states.
- Campaign tabs and approve/reject.
- Activity list.
- Agent Workspace conversation and real task status.
- Public lead form submission.

- [ ] **Step 5: Verify accessibility**

Check keyboard focus on navigation, buttons, inputs, tabs, and drawers. Confirm text contrast, visible focus rings, reduced-motion behaviour, and status text labels.

- [ ] **Step 6: Final report**

Report the pages checked, screenshots captured, flows verified, and any residual visual issues. Do not commit unless explicitly requested.
