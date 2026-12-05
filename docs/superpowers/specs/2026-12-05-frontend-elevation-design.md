# Frontend Elevation — Premium Repositioning Design

**Date:** 2026-12-05 · **Status:** Awaiting approval · **Scope:** Web frontend (Django templates + Tailwind)

## 1. Intent & why

The NOVENTIQ site works and is better-built than most template-grade sites
(consistent server-side auth, full CSRF coverage, ARIA on key widgets, thorough
empty states), but it reads as "clean developer output," not as a premium
commercial product. The goal is to elevate the entire web frontend — visual
identity, design system, components, motion, responsive behavior, accessibility —
while preserving every working feature, the admin-driven brand system, and all
backend behavior.

The chosen direction is **premium repositioning**: keep the flyer-derived
brand tokens (navy/gold, admin-editable) but shift the *feel* toward a premium
B2B/tech-services aesthetic — deeper neutrals, stronger typographic hierarchy,
subtle glass/gradient accents, refined motion.

## 2. Goals

- A centralized, documented design system (tokens + component variants) that
  every page consumes.
- Distinctive, professional typography with a real hierarchy.
- Consistent spacing, radii, shadows, and color semantics (success/warning/
  error/info) — no arbitrary one-off values.
- Refined motion: micro-interactions, entrance reveals, page/section
  transitions — all reduced-motion-safe and layout-shift-free.
- Mobile-first responsive correctness from small phones to large displays.
- Full interactive-state coverage (default/hover/focus/active/disabled/loading/
  success/error) on every control.
- Accessibility at or better than current levels (semantic HTML, keyboard,
  focus visibility, contrast, screen readers).
- Visual QA of every major page in a real browser at multiple viewports.

## 3. Non-goals / anti-goals

- **No backend/business-logic changes.** Views, models, URLs, API contracts,
  auth, and forms' server-side behavior stay untouched (fixing pure presentation
  bugs like a missing currency string in a template is in scope; changing what
  the server computes is not).
- **No dark theme** in this pass. The site is light-only today (`color-scheme:
  light`); the admin color system is single-theme. Listed as a possible later
  enhancement, not this project.
- **No Flutter/mobile restyle** — no Flutter SDK exists on this machine; that
  is a separate future pass.
- **No new runtime JS framework or animation library.** The site is
  server-rendered with 110 lines of vanilla JS; CSS transitions + the existing
  IntersectionObserver reveal pattern carry all motion. GSAP/Framer-style
  libraries would add weight without a genuine advantage here.
- **No wholesale template rewrite.** Templates are extended in place, keeping
  their structure, names, context variables, and URL tags.
- **Anti-goals:** never hardcode the five brand colors (they must keep flowing
  from `SiteSettings` at runtime); never break "admin re-themes the site with
  no rebuild"; never sacrifice accessibility or performance for effects; never
  ship decorative controls that do nothing.

## 4. Constraints

- **Token architecture is fixed:** `SiteSettings` → `base.html` inline
  `:root` vars (`--brand`, `--accent`, `--accent-strong` via `color-mix`,
  `--surface`, `--ink`) → Tailwind v4 `@theme inline` in
  `assets/css/input.css` → utilities. New tokens extend this system; the five
  runtime-injected vars remain the brand source of truth.
- **Build:** Tailwind v4 CLI (`npm run css:build`); committed built
  `static/css/site.css`. Any template/CSS change requires a rebuild for QA.
- **Environment:** Django is not installed on this machine. Step one of
  implementation is creating `.venv` with exactly the pinned
  `requirements.txt` versions (no upgrades) so the app can run for visual QA.
  `flutter`/`dart` absent → Flutter untouched.
- **Runtime JS stays vanilla** (`static/js/main.js`, one file, `defer`).
- **Content is data:** hero copy, services, contacts, highlights, pillars all
  come from the DB — designs must work with variable-length and empty content
  (existing `{% empty %}` branches preserved).

## 5. Approaches considered

**Visual direction (user picked):**
1. Refined evolution of the flyer look — safe, less impact. *Rejected: below
   the "visually exceptional" bar.*
2. **Premium repositioning — CHOSEN.** Keeps admin-editable tokens, upgrades
   feel: deeper neutrals, stronger type, subtle glass/gradient depth, refined
   motion. Balances impact with brand continuity.
3. Bold art direction — highest ceiling, risks conflicting with the printed
   flyer brand. *Rejected.*

**Implementation strategy (builder's call):**
- *Page-by-page polish* — faster to first visible change but produces exactly
  the inconsistency the project lacks. *Rejected.*
- **Token-first, then apply — CHOSEN.** Build the design system layer
  (tokens, component CSS, shared partials) first, then sweep pages top to
  bottom against it. Slightly slower to first visible change; guarantees
  consistency and makes every later page cheap.

## 6. Design decisions

### 6.1 Color
- Keep the five runtime vars untouched as the brand core.
- Add **semantic tokens** (static, not admin-driven): `--success`, `--warning`,
  `--error`, `--info` (+ their subtle background tints), defined once in
  `input.css` and mapped into `@theme` so templates use
  `text-error`/`bg-success-subtle` etc. instead of scattered
  `red-800`/`emerald-50` literals (messages block in `base.html` is the first
  consumer).
- Deepen the neutral ramp: replace ad-hoc `slate-*` literals with a documented
  neutral scale (borders, muted text, subtle surfaces) so hierarchy is
  consistent site-wide.
- Contrast: any token used for text must meet WCAG AA against its actual
  background; `--accent-strong` (color-mix 62% gold) remains the on-light
  gold text color.

### 6.2 Typography
- Add **one display face** for headings, paired with the existing system sans
  for body/UI (keeps body perf and familiarity). Load via `<link>` with
  `preconnect` in `base.html` (no npm dependency; font-display swap; fallback
  stack intact so text never blocks).
  - Direction: a geometric/humanist display with a premium B2B feel (e.g.
    Sora / Space Grotesk class), weights 500–700. Final face chosen during
    implementation from what reads well with the brand and validate contrast;
    it is swappable in one place (`--font-display`).
- Establish a type scale as tokens (display, h1–h4, body-lg, body, sm, xs
  label) with defined line-heights and tracking; headings get tighter
  tracking, labels keep current uppercase-wider treatment.
- Responsive steps: hero/display sizes step down cleanly at `sm`/`md` (no
  viewport-scaled font hacks).

### 6.3 Spacing, shape, depth
- Standardize on a spacing scale (Tailwind's 4px base, but only documented
  steps used in layouts: section padding `py-20`/`py-24`, card padding
  `p-6`/`p-8`, stack gaps `gap-6`).
- Radii: three tiers only — `lg` (controls), `2xl` (cards), `3xl`
  (feature panels); remove stray arbitrary values.
- Shadows: a three-level elevation set (resting, hover, floating) as
  utilities; replace mixed `shadow-sm…shadow-2xl` usage.
- Depth effects: keep the existing subtle blur-blob/gradients as an accent
  *language* (used sparingly on hero and one or two feature bands), plus
  limited backdrop-blur on floating elements. No full-page glassmorphism.

### 6.4 Components (shared partials + base styles)
Create reusable template partials / base-style rules for patterns duplicated
today:
- **Button system** — variants (primary/secondary/ghost/danger),
  sizes (sm/md/lg), and all states incl. loading + disabled, defined once
  (base classes in `input.css` via `@layer components` or a
  `{% include %}`-free class contract) and applied everywhere.
- **WhatsApp/contact CTA** — the green CTA duplicated at 7+ sites becomes one
  partial.
- **Section header** (eyebrow + h2 + lede) — used on every public page.
- **Card** (service, booking, contact, stat) — one elevation/hover language.
- **Form fields** — the existing global field styling is kept and extended:
  explicit label spacing, error/success states, consistent help text.
- **Status badge** — `_status.html` already exists; align colors to semantic
  tokens.
- **Empty states** — one pattern (icon + message + optional action).
- **Loading skeletons** — slot picker gets a skeleton/spinner state beyond
  `aria-busy`; async lists get a shimmer placeholder where feasible without
  JS complexity.
- **Messages/toasts** — restyle the Django messages block to a proper toast
  look with semantic tokens (keep `role="status"` semantics).
- **Tables/reports** (owner reports), **tabs/filters** (agent bookings),
  **pagination** (API-driven pages), **auth screens**, **profile** — brought
  to the same system during the page sweep.

### 6.5 Motion
- **Language:** 150–200ms for state changes (hover/focus), 300–400ms for
  entrances, ease-out for entrances / ease-in-out for in-place; one shared
  duration/easing token set.
- **Micro-interactions:** button hover lift/press, card hover elevation,
  input focus ring transition, icon nudge on link-arrow, nav underline/active
  feedback, `data-confirm` dialogs get a subtle enter animation.
- **Entrances:** extend the existing `data-reveal` pattern with optional
  stagger (`transition-delay` via `--reveal-delay`) for grids/lists; sections
  reveal once, no re-trigger jitter.
- **Scroll:** existing scroll-reveal retained; header shadow on scroll
  retained; no parallax that risks layout shift.
- **All motion** gated by `prefers-reduced-motion: reduce` (already the
  pattern — keep for every new animation) and transform/opacity-only to stay
  compositor-friendly.

### 6.6 Responsive
- Mobile-first sweep: nav (existing toggle kept, refined), hero (single
  column, image scales), stat rows, card grids (1 → 2 → 4), dashboard
  sidebar → topbar behavior, tables → stacked cards on small screens,
  booking slot grid.
- Touch targets ≥44px; no horizontal overflow at 320px; check long
  DB-provided strings (service titles, contact values) truncate gracefully.

### 6.7 Known defects fixed as part of the sweep (presentation-level only)
- Missing `{{ company.currency }}` on `services_list.html` / `service_detail.html`.
- Hardcoded admin pk `1` → `company.pk` in two templates.
- Hardcoded brand in `500.html` (accept partial: error pages render outside
  context processors — keep a sensible static fallback, remove stale literals
  where context allows).
- Dead `featured_services` context: render a featured treatment on home (or
  remove the context use — decision: **render it**, it's an admin feature
  with zero effect today).
- Duplicate WhatsApp markup → shared partial.
- `agent_bookings` status buttons get per-row `aria-label`s.
- Currency/brand hardcodes in Flutter — out of scope (no SDK).

## 7. Visual QA plan (Phase 6)

- Create `.venv`, install pinned `requirements.txt`, `migrate`, `seed_content`
  so a real DB with flyer content exists (dev settings, local only).
- `npm run css:build` after each styling change.
- Run the site locally; inspect every major page (home, about, services
  list/detail, contact, login, signup, client/agent/owner dashboards, booking
  flow, profile, 404) at 320/375/768/1024/1440px via Playwright screenshots.
- Existing scripts (`scripts/check_site.py`, `scripts/smoke_test.py`,
  `manage.py test`) run as regression gates after the sweep.
- Known limitation to report honestly: visual QA requires the local env; if
  setup fails, fall back to code-level review and say so explicitly.

## 8. What's left to the builder

The implementation plan (phased, prioritized) is written after this doc is
approved: token layer → shared components/partials → page sweep (public →
auth → dashboards) → motion pass → responsive/a11y pass → visual QA loop →
regression run. Exact file-by-file steps belong to that plan.
