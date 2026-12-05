# Frontend Elevation — Premium Repositioning Design

**Date:** 2026-12-05 · **Status:** Awaiting approval (builder check complete — see §9; DESIGN.md reconciled — see §10) · **Scope:** Web frontend (Django templates + Tailwind)

**Global style authority:** `DESIGN.md` (project root) — "MY-APP Design
System," Liquid Glass style. This doc defines project scope and process;
DESIGN.md governs visual language. Where they overlap, DESIGN.md wins on
style, this doc wins on scope/process.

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
refined motion — expressed through the **Liquid Glass** material language
defined in `DESIGN.md`: floating translucent chrome, frosted depth, pill
controls, rim highlights, over atmospheric anchors (the flyer photo, the dark
navy band, gradient depth fields), while dense content surfaces stay solid.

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
- **No new imagery** — all factual/brand imagery stays (flyer, OG image).
  The hero is designed *around* the existing flyer photo (better framing,
  depth, background composition). No generated or replacement photographic
  assets in this pass.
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

- **`DESIGN.md` is the source of truth for visual language** (style, tokens,
  component rules, accessibility). Its Existing Project Refactor Mode and
  Preservation Rules apply: patch section-by-section, preserve all content,
  routes, media, CTAs, forms and section order; restyle inconsistent
  sections rather than removing them; stop and ask before any removal.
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
- **Contrast policy (runtime-color reality):** the five brand vars are
  admin-editable at runtime, so AA cannot be build-enforced against unknown
  values. Policy: (1) all contrast QA is verified against the **seeded
  default palette**; (2) the design system documents **usage rules** — gold
  small text on light always uses `--accent-strong`, white-on-brand text is
  restricted to medium/large sizes where the default navy passes, semantic
  tokens are static and always AA by construction; (3) **no runtime
  luminance-adjustment layer** (would violate the no-rebuild anti-goal).
  Admins who change brand colors accept responsibility for their choices;
  the usage rules are documented where the admin edits colors.

### 6.2 Typography
- Add **one display face** for headings, paired with the existing system sans
  for body/UI (keeps body perf and familiarity). **Self-hosted**: 1–2 woff2
  files committed under `static/fonts/`, `@font-face` with
  `font-display: swap`, fallback stack intact so text never blocks. No
  third-party origin, no npm dependency, no build step — first-party only.
  - Direction: a geometric/humanist display with a premium B2B feel (e.g.
    Sora / Space Grotesk class), weights 500–700. Final face chosen during
    implementation from what reads well with the brand and validate contrast;
    it is swappable in one place (`--font-display`), which becomes
    `DESIGN.md`'s `displayFamily` slot (currently a placeholder — the project
    has no display font today).
- Establish a type scale as tokens (display, h1–h4, body-lg, body, sm, xs
  label) with defined line-heights and tracking; headings get tighter
  tracking, labels keep current uppercase-wider treatment.
- Responsive steps: hero/display sizes step down cleanly at `sm`/`md` (no
  viewport-scaled font hacks).

### 6.3 Spacing, shape, depth (per DESIGN.md tokens)
- Spacing scale: **4/8/12/16/24/32/48px** (DESIGN.md) — maps to Tailwind
  `1/2/3/4/6/8/12`; no one-off values outside the scale.
- Radii — resolving DESIGN.md's internal tension (tokens 4/8/12 vs Liquid
  Glass pills/18–32px): **sm 4px** compact controls, **md 8px** standard
  inputs/cards, **lg 12px** feature surfaces; **full pills** for controls,
  chips and glass capsules; **18–24px reserved for hero/glass modules only**.
  Existing `rounded-2xl`/`rounded-3xl` cards tighten to 12px in the sweep.
- Shadows: three-level elevation set (resting, hover, floating); replace
  mixed `shadow-sm…shadow-2xl` usage. Glass surfaces additionally get the
  DESIGN.md material recipe (tint + rim border + inner highlight + shadow).
- Depth: the existing blur-blobs/gradients become the atmospheric base layer
  the Liquid Glass system requires — extended deliberately, not everywhere.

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
- **Language (DESIGN.md caps):** `fast 120ms` state changes, `normal 180ms`
  transitions, `slow 260ms` entrances — nothing exceeds 260ms; ease-out for
  entrances / ease-in-out for in-place; one shared duration/easing token set.
- **Micro-interactions:** button hover lift/press, card hover elevation,
  input focus ring transition, icon nudge on link-arrow, nav underline/active
  feedback. **`data-confirm` keeps native `window.confirm()`** — it cannot
  animate, and a custom modal would add focus-trap/screen-reader risk for
  marginal gain; a custom accessible confirm dialog is a possible later
  enhancement, not this pass.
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
  sidebar → **refined stacked nav card (CSS-only; no hamburger/toggle JS on
  dashboards)**, tables → stacked cards on small screens, booking slot grid.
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

### 6.8 Liquid Glass application map (per DESIGN.md)

**Material recipe** (every glass surface): backdrop-blur + translucent tint
+ rim border (white/ink at low alpha) + inner highlight + soft shadow, with
a solid-tint fallback where `backdrop-filter` is unavailable.

**Where glass goes (chrome-first, per DESIGN.md "convert only surfaces that
naturally benefit"):**
- Public nav (floating capsule chrome), hero CTA capsule (brightest glass
  object in view), hero photo frame treatment, contact/WhatsApp pills,
  location badge, stat chips, the pillar cards on the dark navy band,
  dashboard nav card accent + selected states, status badges, toast messages.
- Atmospheric bases: hero (surface gradient + blobs + flyer photo), the dark
  `bg-brand` "Why us" band, section depth fields.

**Where glass never goes (DESIGN.md rules):** forms, tables, long reading
areas, dense dashboard data — solid or lightly tinted surfaces only;
dialogs/menus get stronger tint than decorative widgets.

**Discipline:** one dominant glass moment per view; no glass-inside-glass;
mobile simplifies to fewer stacked surfaces that never cover headings, CTAs
or touch targets; specular highlights only on hover/selected/hero surfaces;
every change re-verified for contrast and reduced-motion.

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
- After each section sweep, run **DESIGN.md's Style Checklist** (first
  viewport has real content, every glass surface has a readable boundary,
  text legible on final material desktop + mobile, focus/error states
  stronger than decorative highlights, fallbacks present).

### 7.1 Blocking review checkpoint

After the token + shared-component layer is done (before the 25+ template
sweep), present screenshots of 2–3 representative pages (home, one dashboard,
one auth/list page) for **human sign-off on the direction**. The sweep does
not start until approval. This is also the moment to react to the fidelity
bar by eye and to share a reference URL, if any. Final review happens at the
end of the full sweep (Phase 8).

## 8. What's left to the builder

The implementation plan (phased, prioritized) is written after this doc is
approved: token layer → shared components/partials → **blocking screenshot
checkpoint (§7.1)** → page sweep (public → auth → dashboards) → motion pass →
responsive/a11y pass → visual QA loop → regression run. Exact file-by-file
steps belong to that plan.

## 9. Builder-check resolutions (2026-12-05)

Seven reviewer questions; six settled by the design owner's calls, one by the
user:

1. **AA vs runtime colors** → usage-rule policy (§6.1). *Design call.*
2. **`data-confirm` animation** → dropped; native confirm kept (§6.5). *Design call.*
3. **Dashboard mobile nav** → CSS-only stacked-card refinement (§6.6). *Design call.*
4. **Font delivery** → self-hosted woff2 (§6.2). *Design call.*
5. **Imagery scope** → **user answered: keep flyer, refine treatment**; no new
   imagery (§3 non-goal).
6. **Mid-build checkpoint** → scheduled as blocking step (§7.1). *Design call.*
7. **Fidelity bar** → judged by eye at the §7.1 checkpoint against real
   screenshots. *Design call.*

## 10. DESIGN.md reconciliation (2026-12-05)

User supplied `DESIGN.md` (project root) as the global design look. Verdict:
compatible — its Existing Project Refactor Mode, preservation rules,
contrast gate, and token discipline match this doc's constraints. Adopted
with five resolutions:

1. **Light-surface glass** → glass concentrates on atmospheric anchors (flyer
   photo, navy band, chrome/pills); dense light surfaces stay solid; strong
   rim/tint/shadow on light glass. (§6.8)
2. **Radius tension inside DESIGN.md** (tokens 4/8/12 vs liquid 18–32/pills)
   → tokens for standard surfaces, pills for controls, 18–24px hero-only;
   existing 16–24px cards tighten to 12px. (§6.3)
3. **`displayFamily` placeholder** → project has no display font; the
   self-hosted display font fills that slot. *Flagged for user override.*
4. **Motion ceiling** → adopted DESIGN.md's 120/180/260ms (replaces the
   earlier 150–400ms range). (§6.5)
5. **Cost/perf** → chrome-first application, solid blur fallbacks, one glass
   moment per view, checkpoint before the sweep. (§6.8, §7.1)
