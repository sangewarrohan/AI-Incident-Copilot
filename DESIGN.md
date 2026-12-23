# DESIGN: AI Incident Copilot

**Status:** Draft v1 — awaiting approval
**Depends on:** PRD.md (approved)
**Date:** 2026

---

## 1. Visual direction

Avoid the generic "AI dashboard" look (purple gradients, glassmorphism, glowing cards, Inter-everything). Instead: a **calm, editorial, operations-console** aesthetic — like a well-typeset runbook. Dense where useful, quiet where not. One strong accent colour, warm neutrals, monospace for data.

Keywords: precise, trustworthy, legible, low-glare, no decoration.

## 2. Colour tokens

Light-first with a first-class dark mode. Tokens defined as CSS variables; dark mode via `prefers-color-scheme` + manual toggle.

| Token | Light | Dark | Use |
|---|---|---|---|
| `--bg` | `#F7F5F0` (warm paper) | `#0E0F12` | Page background |
| `--surface` | `#FFFFFF` | `#16181D` | Cards, panels |
| `--surface-2` | `#F0EDE6` | `#1E2026` | Nested panels, table stripes |
| `--border` | `#E3DFD5` | `#2A2D34` | Dividers |
| `--text` | `#1A1A1A` | `#E8E6E1` | Body text |
| `--text-muted` | `#6B665C` | `#8A867D` | Secondary text |
| `--accent` | `#C2410C` (burnt orange) | `#F97316` | Primary actions, links, focus |
| `--accent-soft` | `#FBE9E2` | `#3A1F14` | Accent backgrounds |
| `--danger` | `#B91C1C` | `#F87171` | Errors, critical incidents |
| `--warn` | `#A16207` | `#FBBF24` | Warnings, high severity |
| `--ok` | `#15803D` | `#4ADE80` | Healthy, resolved |
| `--info` | `#1D4ED8` | `#60A5FA` | Info, medium severity |

Severity colour map: critical=`--danger`, high=`--warn`, medium=`--info`, low=`--text-muted`.

## 3. Typography

- **UI / body:** `IBM Plex Sans` (400, 500, 600) — warm, technical, not overused
- **Data / code / IDs / timestamps:** `IBM Plex Mono` (400, 500)
- **Display (landing hero, page titles):** `Fraunces` (serif, 500/700) — editorial character, distinct from dashboards
- Base size 16px, scale 1.125 (major second). Line-height 1.5 body, 1.2 headings.
- Tabular numerals (`font-variant-numeric: tabular-nums`) on all metrics.

## 4. Spacing & layout

- 8px base grid. Spacing scale: 4, 8, 12, 16, 24, 32, 48, 64.
- Content max-width 1280px for app, 720px for prose (policies, runbooks).
- Side gutter 16px mobile, 24px desktop.
- Cards: 12px radius, 1px border, no shadow (use border + surface). Elevation only for modals/dropdowns (soft shadow).
- Dense tables use 8px vertical padding; comfortable lists 12px.

## 5. Components

- **Button:** primary (accent fill), secondary (border), ghost (text). 36px height default, 32px compact. Focus ring 2px accent offset 2px.
- **Input:** 40px height, 8px radius, border on focus becomes accent. Error state red border + message below.
- **Card/Panel:** surface bg, border, 12px radius, optional header row with title + actions.
- **Badge:** severity pills with colour + text (never colour-only). 6px radius, 12px horizontal padding.
- **Table:** sticky header, zebra striping via `--surface-2`, row hover.
- **Chart (Recharts):** line/area for time series, bar for comparisons. Accent + muted palette; gridlines `--border` at 40% opacity; no 3D. Tooltips use mono font.
- **Timeline:** vertical rail with coloured dots per event type; expandable entries.
- **Chat:** bubble-free. Left-aligned messages with role label and timestamp; citations as numbered superscripts linking to evidence drawer.
- **Toast:** top-right, 4s auto-dismiss, manual close, ARIA live region.
- **Modal:** centred, max 560px, focus trap, ESC to close.
- **Empty state:** illustration-free; icon + one sentence + primary action.
- **Skeleton:** shimmer on `--surface-2`.

## 6. Navigation

- **App (logged in):** left sidebar (collapsible on mobile) with logo, nav items (Dashboard, Incidents, Models, Admin), user menu at bottom. Top bar: service selector, time range, theme toggle, notifications bell.
- **Public site:** top nav: logo, Features, How it works, Pricing (placeholder), Docs, Contact, "Request demo" button. Footer with links + legal.
- **Mobile:** sidebar becomes bottom sheet / hamburger; sticky CTA on landing.

## 7. Forms

- Label above input, helper text below, error text below in `--danger`.
- Required fields marked with `*` + `aria-required`.
- Inline validation on blur; submit-time full validation.
- Demo request form fields: name, work email, company, role, message (optional). All validated; email format checked.
- No non-essential cookies set before consent (cookie banner with accept/reject).

## 8. States (every page)

Loading (skeleton), empty (icon + sentence + action), error (message + retry), success. No blank screens.

## 9. Responsive breakpoints

- `sm` 640px, `md` 768px, `lg` 1024px, `xl` 1280px.
- Dashboard: 1 col mobile, 2 col tablet, 3-4 col desktop.
- Incident page: stacked mobile, side-by-side (timeline left, evidence right) ≥1024px.
- Touch targets ≥ 44px.

## 10. Accessibility

- WCAG 2.1 AA minimum.
- Semantic HTML, one `<h1>` per page.
- All interactive elements keyboard reachable; visible focus rings.
- Colour contrast ≥ 4.5:1 text, 3:1 large text/UI.
- `aria-live` for toasts and streaming chat.
- Alt text on meaningful images; empty `alt=""` on decorative.
- Reduced motion: respect `prefers-reduced-motion` (disable chart animations, shimmer).
- Skip-to-content link.

## 11. Page layouts (key screens)

- **Landing:** hero (headline + sub + CTA + product screenshot), features grid (3 cols), how-it-works (3 steps), social proof (placeholder quotes marked review), final CTA, footer.
- **Dashboard:** service health strip (top), KPI cards row, time-series grid (2x2), recent alerts list.
- **Incident list:** filters bar, table (severity, service, status, started, duration), pagination.
- **Incident page:** header (title, severity, status, actions), timeline (left 60%), evidence + root cause + chat (right 40%, tabs).
- **Model performance:** metric cards, comparison table, confusion-ish counts, drift chart.
- **Admin:** tabs (Users, Services, Thresholds, Models, Retention, Audit log).
- **404:** large "404", short message, link home + search.
- **Privacy/Terms:** prose layout, last-updated date, table of contents.

## 12. Public website SEO (per checklist)

- Unique `<title>` (50-60 chars) and `<meta name="description">` (150-160 chars) per page.
- Favicon set: 16, 32, 180 (apple-touch), 192, 512 + maskable; `site.webmanifest`.
- OG image 1200x630 (single branded image, compressed).
- `robots.txt`: allow public paths; disallow `/app`, `/api`, `/admin`. `sitemap.xml` lists public pages only.
- Logged-in routes: `<meta name="robots" content="noindex,nofollow">` (plus auth).
- Alt text rules as above.

## 13. Dark mode

- Default: follow system preference. Toggle persists in localStorage (per-viewer convenience only).
- Both themes tested for contrast. Charts re-theme on toggle.

## 14. Assumptions & decisions needing approval

1. Font hosting: self-host IBM Plex + Fraunces via `next/font` (no external requests) — recommended.
2. Single accent (burnt orange) — confirm or propose alternative.
3. No illustration/icon library beyond Lucide (MIT) — confirm.
4. OG image created as a simple branded SVG/PNG — confirm approach (no paid design tool).
5. Cookie banner only if non-essential cookies used; analytics chosen in PRD (Plausible/Umami) is cookieless → no banner needed if we stick to that. Confirm.

---

**Next step (pending approval):** ARCHITECTURE.md — stack with reasons, data flow, folder structure, auth, ML and LLM design, configuration, error handling, security boundaries, testing, deployment. Reply "approved" or list changes.
