# Growth OS Premium Light Redesign — Design

Date: 2026-12-13
Status: Approved 2026-12-13
Scope: Frontend visual system and component presentation. No backend, route, or product-structure changes.

## Intent

Upgrade the existing Growth OS frontend into a premium AI operating system: clean light surfaces, editorial typography, restrained emerald and indigo accents, carefully presented agent mascots, layered workspace panels, subtle depth, and polished transitions.

This is a visual redesign of an existing product. The application must continue to do exactly what it does today.

## Product Guardrails

These are hard constraints:

- Preserve every existing route and page.
- Preserve every navigation label and destination.
- Preserve the page hierarchy and information architecture.
- Do not create a new landing page or marketing site.
- Do not merge, split, add, or remove pages.
- Do not remove or rename features.
- Do not change business logic, API contracts, authentication, workflow execution, or agent architecture.
- Do not replace real data with mock data.
- Do not fabricate agent activity or progress.
- Do not replace existing mascot assets.
- Improve presentation only; internal component structure may change only when behaviour and public interfaces remain intact.

## Audit Summary

Audit performed before design changes.

### Stack and dependencies

- React 18, TypeScript, Vite 6, React Router 6.
- Recharts 2 for charts.
- Plain CSS. No Tailwind.
- No animation library installed. Use CSS transitions/keyframes rather than adding another dependency.
- No icon library installed. Preserve existing inline/icon usage; do not introduce an unrelated icon set.

### Existing routes

- `/login`
- `/f/:brandId` public lead form
- `/agents` agent workspace
- `/agents/:agentId` agent workspace
- `/` Command Center
- `/setup`
- `/campaigns/:id` campaign review
- `/leads`
- `/discover` Lead Engine
- `/dashboard`
- `/agents/manage` agent management
- `/activity`
- `/integrations`

### Existing shell and navigation

- `Layout` provides the shared sidebar for most authenticated pages.
- Agent Workspace is a standalone full-screen route with its own three-pane shell.
- Sidebar labels currently include Command Center, Leads, Lead Engine, Dashboard, Agents, Activity, Integrations.
- Preserve these labels exactly.

### Existing styles and components

- `frontend/src/styles.css` contains the shared shell, page and component styling.
- `frontend/src/agent-workspace.css` contains the standalone workspace styling.
- Both stylesheets contain many hardcoded dark-theme and green-accent values.
- `Dashboard.tsx` hardcodes Recharts colours and tooltip styling.
- `Agents.tsx` contains an inline green tool-chip override.
- Reusable components include `Layout`, `Badge`, `KpiCard`, `ScoreBar`, `SourceList`, `TaskTimeline`, `AgentChatDrawer`, `IntegrationEditor`, and `AgentMascot`.

### Assets

- Existing mascot GIFs: `poses`, `expressions`, `glossy`, `neon`.
- 28 generated state PNGs and 10 portraits in `frontend/public/mascots`.
- No stock photography should be added.

### Existing animation

- CSS keyframes only: page fade, spinner, drawer slide.
- No Framer Motion or other animation dependency.
- Keep animation lightweight and CSS-based unless an existing dependency is already present.

### Actual product naming

- The analytics page is `Dashboard`; do not rename it to Analytics.
- Lead discovery is `Lead Engine`.
- Agent management is the existing `Agents` page at `/agents/manage`.
- There is no Calendar page in the current app; do not invent one.

## Why

- The current product reads as two visual systems: a dark neutral/emerald shell and a dark indigo agent workspace.
- Dense spacing, very small labels, and many equally weighted panels reduce perceived quality.
- Mascots are a core product identity but need more deliberate presentation against the interface.
- A single light design system with editorial hierarchy will feel more premium, trustworthy, and coherent.

## Goals

- One premium light theme across every existing page.
- Strong editorially structured page headers and typography.
- Controlled density: more whitespace and clearer hierarchy without turning pages into landing pages.
- Emerald for success/growth, indigo for primary/AI identity, blue for active processes and links, lavender sparingly for creative/AI highlights.
- Present existing mascots consistently and prominently where they already appear.
- Keep charts, tables, forms, and workflow states professional and readable.
- Preserve all existing interactions and functional behaviour.
- Maintain responsive use at 1440, 1366, 1024, 768, and 390px.
- Meet accessibility requirements, including reduced motion.

## Non-goals

- No page-structure redesign.
- No new routes, pages, features, or navigation items.
- No renaming of pages or navigation labels.
- No backend, API, database, auth, or provider changes.
- No new mock data.
- No replacement of mascot artwork.
- No dark-mode toggle.
- No animation library addition.
- No wholesale component API rewrites.

## Anti-goals

- Generic admin-dashboard or AI-template appearance.
- Excessive glassmorphism, gradients, glows, neon borders, or heavy shadows.
- Overly rounded cards everywhere.
- Rainbow chart palettes or competing accents.
- Tiny typography used to fit more content.
- Decorative illustrations unrelated to agents or product data.
- Constant motion or animations that delay interaction.
- Fake activity, fake progress, or fabricated agent states.
- Changing page purpose or hierarchy to make screenshots look different.

## Approaches Considered

1. **Token-only light theme.** Replace variables and add overrides. Fast, but hardcoded dark/green values and density problems remain.
2. **Design-system pass with component and page visual refinements.** Rebuild tokens, migrate hardcoded values, improve shared components, open spacing, refine page presentation, and preserve all routes and behaviour. Recommended.
3. **Full page-by-page redesign.** Rebuild layouts and information architecture. Rejected because it conflicts with the product guardrails.

Chosen: **Approach 2.**

## Design System

### 1. Colour tokens

Create a semantic token layer in `styles.css`, with legacy aliases where useful during migration.

```css
:root {
  color-scheme: light;

  --app-bg: #f8fafc;
  --sidebar-bg: #f1f5f9;
  --surface: #ffffff;
  --surface-secondary: #f8fafc;
  --surface-elevated: #ffffff;
  --surface-hover: #eef2f7;
  --border: #e2e8f0;
  --border-soft: #eef2f7;

  --text: #0f172a;
  --text-secondary: #475569;
  --text-tertiary: #64748b;
  --muted: #94a3b8;
  --disabled: #cbd5e1;

  --indigo: #4f46e5;
  --indigo-hover: #4338ca;
  --indigo-soft: #eef2ff;
  --blue: #3b82f6;
  --blue-soft: #eff6ff;
  --emerald: #00b77c;
  --emerald-soft: #ecfdf5;
  --emerald-muted: #78d9b1;
  --lavender: #8b5cf6;
  --lavender-soft: #f5f3ff;

  --working: #3b82f6;
  --completed: #00b77c;
  --waiting: #d97706;
  --approval: #ea580c;
  --failed: #dc2626;
  --idle: #94a3b8;

  --link: #2563eb;
  --working-text: #1d4ed8;
  --completed-text: #047857;
  --waiting-text: #b45309;
  --approval-text: #c2410c;
  --failed-text: #b91c1c;
  --idle-text: #475569;

  --radius-sm: 10px;
  --radius-md: 12px;
  --radius-lg: 14px;
  --shadow-card: 0 1px 2px rgba(15, 23, 42, 0.04), 0 1px 3px rgba(15, 23, 42, 0.03);
  --shadow-popover: 0 8px 24px rgba(15, 23, 42, 0.08);
}
```

Legacy aliases during migration: `--bg` → `--app-bg`, `--panel` → `--surface`, `--panel-2` → `--surface-secondary`, `--accent` → `--indigo`, `--accent-2` → `--indigo-hover`, `--green` → `--completed`, `--yellow` → `--waiting`, `--red` → `--failed`.

Accessibility: `--muted` is for non-essential decoration only. The `.muted` utility maps to `--text-tertiary` (#64748B). Meaningful status text and links use the darker `*-text` tokens above; base accent hues remain for dots, borders, and soft tints.

### 2. Typography

- Use Inter for all product UI and headings.
- Keep JetBrains Mono for code and script-like content.
- Remove Plus Jakarta Sans from the app font stack so the interface has one voice.
- Desktop type scale:
  - Page heading: `clamp(32px, 3vw, 42px)`, weight 650–700, letter-spacing `-0.03em`.
  - Section heading: 24px, weight 600.
  - Card heading: 17–19px, weight 600.
  - Body: 14–16px, line-height 1.5–1.6.
  - Navigation: 13–14px.
  - Metadata: 11–12px.
- Use regular and medium weights for most UI. Reserve bold for page headings, metrics, and key labels.
- Avoid 9–10px text except compact uppercase eyebrows and badges.
- Placeholders use `--text-tertiary`.

### 3. Spacing, radii, and depth

- Spacing scale: 4, 8, 12, 16, 20, 24, 32, 40, 48px.
- Sidebar width: 252px.
- Main maximum width: 1400px.
- Main padding: 40px desktop, 32px at 1366/1024, 20–24px mobile.
- Page gap: 28px desktop, 20px mobile.
- Grid gap: 20–24px.
- Panel padding: 24px; compact panels 18–20px.
- Card padding: 16–18px.
- Radii: 10px controls, 12px cards, 14px panels.
- Card shadow: only `--shadow-card`. Reserve `--shadow-popover` for menus/drawers.
- Prefer borders and layered surfaces over gradients and heavy shadows.

### 4. Sidebar and navigation

- Background: `--sidebar-bg`.
- Border-right: `--border`.
- Preserve all labels and destinations exactly.
- Refine alignment, spacing, and active states.
- Nav item: 13.5px, 10px 12px padding, 4px gap.
- Hover: `--surface-hover`.
- Active: soft indigo tint, indigo text, thin indigo border or indicator; no bright filled block.
- User card and sign-out remain visible and accessible.
- Keep the existing text-first navigation; do not add a new icon set.

### 5. Panels, cards, tables, and badges

- Panels: white surface, 1px `--border`, 12–14px radius, `--shadow-card`.
- Nested cards: `--surface-secondary`.
- Dividers: `--border` / `--border-soft`.
- Tables: header on `--surface-secondary`, 13px text, comfortable row padding, subtle row separators.
- Badges: soft tint, thin border, 11px text. Success uses emerald, active uses blue, warnings use amber, destructive uses red.
- Empty, loading, and error states keep their existing semantics but use light surfaces and readable text.

### 6. Buttons, inputs, and focus

- Primary: indigo background, white text; hover darker indigo.
- Success: emerald background or emerald-tinted secondary style; use sparingly.
- Secondary: white background, `--border`, dark slate text; hover `--surface-hover`.
- Ghost: transparent with hover surface.
- Danger: soft red surface and red text.
- Inputs: white background, `--border`, dark text, 40–42px height.
- Focus: indigo border plus a 3px translucent indigo ring.
- Links use `--link`; active-process indicators use `--blue`.
- Buttons and inputs meet 40px touch-target sizing on mobile.

### 7. Agent identity and mascots

Preserve all existing mascot assets and rendering model.

- Mascot sizes remain consistent within each context: roster, hero, context panel, chat.
- Use `object-fit: contain` or `cover` as appropriate; never stretch.
- Keep transparent backgrounds.
- Add subtle identity-coloured rings and low-opacity glows behind mascots.
- Use identity colours for small dots, labels, and hover accents only.
- Do not colour whole cards by agent identity.
- Status remains driven by real task events. Do not fabricate thinking, working, or completion states.
- Idle float/breathing, message entrance, and status transitions use CSS only.
- Respect `prefers-reduced-motion`.

Agent identity accents:

| Identity | Colour |
| --- | --- |
| Chief of Staff / Orchestrator | `#6366F1` |
| Research Agent | `#0891B2` |
| Strategy Agent | `#4F46E5` |
| Campaign Agent | `#D97706` |
| Creative Agent | `#DB2777` |
| Video Agent | `#2563EB` |
| Lead Generation Agent | `#0F9F8F` |
| LinkedIn Agent | `#0284C7` |
| Calendar Agent | `#EA580C` |
| Analytics Agent | `#7C3AED` |

The internal `orchestrator` key and visible label stay unchanged. The Chief of Staff palette applies to the existing orchestrator identity.

### 8. Agent Workspace

Preserve the existing three-pane structure, routes, roster, conversation history, composer, workflow context, and mobile overlays.

This page is already considered visually strong. Treat it as a **minimal-change** page:

- Keep the existing three-pane composition, section order, mascot placement, mascot sizes, GIF usage, and all interactions.
- Keep the current hero/section structure rather than redesigning it.
- Apply the shared light tokens to surfaces, borders, text, status chips, composer, and right-side context.
- Keep the mascot artwork and GIFs unchanged.
- Use identity accents only where they already exist or through small CSS-only refinements; do not introduce a new layout layer.
- Preserve the existing real task-state presentation.
- Mobile panels remain the existing overlays, restyled for the light theme.

### 9. Page presentation

No page structure changes. Visual refinements only.

- **Command Center:** editorial page header, calmer two-panel composition, better form proportions, clearer primary action, refined example chips, light workflow timeline.
- **Agent Workspace:** as above.
- **Leads:** stronger table typography, clearer import/capture/review hierarchy, readable score presentation, comfortable row separators.
- **Lead Engine:** calmer form grouping, clearer result header, readable discovery table.
- **Dashboard:** KPI cards wrap at comfortable widths; charts use emerald and indigo; chart grids, legends, labels, and tooltips use light tokens.
- **Campaigns:** clearer review header, light tabs, spacious creative previews, readable strategy panels, clear approval controls.
- **Agents:** white agent cards, refined status badges, subtle mascot/avatar presentation where applicable, light chat drawer.
- **Activity:** clearer timestamp/action/actor hierarchy with more row spacing.
- **Integrations:** light cards, clear connected/disconnected states, restrained provider monogram tiles if no icons exist, readable credential forms and actions.
- **Setup:** stays inside the existing shell and route; light panels and calmer spacing.
- **Login / Public Lead Form:** centered white cards on the app background, indigo primary actions, no dark backgrounds or green glow.

### 10. Data visualisation

- Use emerald for positive/growth series and indigo for primary comparison series.
- Avoid multicolour chart palettes.
- Grid lines: `--border`.
- Axis labels: `--text-tertiary`.
- Tooltips: white surface, `--border`, `--shadow-popover`.
- Keep existing chart data, dimensions, and interactions.
- Use CSS variables where Recharts supports them; otherwise use a small shared TS token map that mirrors the CSS values.

### 11. Components

Improve existing shared components without changing their public interfaces:

- `Layout`
- `Badge`
- `KpiCard`
- `ScoreBar`
- `SourceList`
- `TaskTimeline`
- `AgentChatDrawer`
- `IntegrationEditor`
- `AgentMascot`

Add internal style helpers or small presentational primitives only if they do not change existing imports or behaviour. Do not replace working components with a parallel design system.

### 12. Motion

No animation library is installed; use CSS.

- Page and panel entrance: short opacity/translate fade.
- Navigation and button hover: 150ms ease.
- Mascot idle: slow, low-amplitude float or breathing.
- Status change: brief colour/opacity transition.
- Workflow stage update: subtle highlight tied to real task state.
- Message appearance: short fade/translate.
- Drawer/modal: short slide/fade.
- Chart animation: retain Recharts defaults where already present.
- Avoid constant movement, bouncing, parallax, or glow pulsing.
- Respect `prefers-reduced-motion`.

### 13. Responsive behaviour

Preserve the product at every size.

- 1440px: full shell and workspace layout; generous spacing.
- 1366px: same structure with slightly tighter main padding.
- 1024px: collapse or overlay side panels where already supported; avoid compressed tables.
- 768px: single-column grids where existing; navigation remains usable.
- 390px: stack content, keep controls at least 40px, no horizontal overflow, preserve every feature.
- Agent Workspace retains its existing mobile drawer/overlay behaviour.
- Tables use existing `.table-wrap` horizontal containment where necessary; improve legibility rather than hiding data.

### 14. Accessibility

- Normal text meets WCAG AA contrast.
- Do not use `--muted` for meaningful text.
- Status is communicated with text plus colour.
- Focus-visible rings are present on all interactive controls.
- Inputs have clear labels and focus states.
- Touch targets are at least 40px on small screens.
- Reduced-motion support remains.
- Preserve semantic HTML and existing labels/ARIA attributes.

## Files Expected to Change

- `frontend/src/styles.css` — tokens, shell, shared components, page components, responsive rules.
- `frontend/src/agent-workspace.css` — light workspace tokens and component styles.
- `frontend/src/agentWorkspace.ts` — agent identity accent values.
- `frontend/src/pages/AgentWorkspace.tsx` — wire identity accents into existing mascot/roster/context elements if needed.
- `frontend/src/pages/Dashboard.tsx` — chart colours and tooltip styling.
- `frontend/src/pages/Agents.tsx` — remove inline green override.
- `frontend/index.html` — light theme-color and font loading adjustments.
- `frontend/src/components/*` — targeted visual fixes where inline colours or light-theme assumptions exist.
- `frontend/src/App.tsx` — only if a visual wrapper is strictly required; no route changes.
- Backend files: none.

## Execution Phases

1. **Audit** — completed above.
2. **Design system** — tokens, typography, spacing, surfaces, states, motion.
3. **Incremental implementation** — shared shell and components first, then pages one at a time, then Agent Workspace.
4. **Visual quality control** — every page at desktop, tablet, and mobile sizes.
5. **Functional regression testing** — every route, form, API call, agent conversation, workflow, integration, and approval action.

## Verification

- `npm.cmd run build` passes.
- Visual checks at 1440, 1366, 1024, 768, and 390px.
- Manual flows: login, setup, Command Center, Leads import/add/override, Lead Engine sample, Dashboard brand switch, Agents create/edit/chat, Integrations save/test, Campaign tabs/approval, Activity, Agent Workspace send/roster, Public Lead Form.
- Confirm every navigation label and route still matches the audit.
- Check keyboard focus, contrast, reduced motion, and console errors.
- Search for leftover dark-theme values and hardcoded green accents after migration.

## Left to the Builder

- Exact shadow opacity, border tint, and micro-spacing within the supplied scale.
- Whether mascot glows use `color-mix` or a small JS helper for broad browser support.
- Final chart token implementation for Recharts.
- Small responsive adjustments that preserve the existing structure.
- Minor accessibility-driven wording or label fixes, without changing product meaning.
