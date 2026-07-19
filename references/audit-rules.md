# UI Audit Rules — Detailed Reference

Comprehensive rules for each audit domain. Each rule includes priority (Critical/High/Medium/Low),
the problem it prevents, and a concrete fix pattern.

---

## Table of Contents

- [Baseline UI](#baseline-ui)
- [Accessibility](#accessibility)
- [Metadata](#metadata)
- [Motion Performance](#motion-performance)
- [Taste](#taste)

---

## Baseline UI

Opinionated UI quality rules to prevent generic "AI slop" aesthetics.

### Stack

| Rule | Priority | Details |
|------|----------|---------|
| Use Tailwind CSS defaults | High | Use built-in scale values. Never invent custom spacing, colors, or breakpoints unless design requires it. |
| Use `cn()` utility | Medium | Combine `clsx` + `tailwind-merge` for conditional class composition. |
| JS animation via `motion/react` | Medium | When JS animation is needed, use Framer Motion (`motion/react`). |
| CSS animation via `tw-animate-css` | Low | For simple micro-animations (fade, slide), prefer CSS-only via Tailwind animate plugin. |

### Components

| Rule | Priority | Details |
|------|----------|---------|
| Use accessible primitives | Critical | Build on Base UI, React Aria, or Radix. Never mix primitive systems in one project. |
| `aria-label` on icon-only buttons | Critical | Every button without visible text needs an accessible name. |
| Never rebuild keyboard/focus behavior | High | Use primitive libraries for focus traps, roving tabindex, arrow key navigation. |

### Interaction

| Rule | Priority | Details |
|------|----------|---------|
| `AlertDialog` for destructive actions | High | Delete, remove, cancel subscription — always require explicit confirmation. |
| Use `h-dvh` not `h-screen` | High | `h-screen` ignores mobile browser chrome. `dvh` adapts to dynamic viewport. |
| Respect `safe-area-inset` | Medium | For mobile: pad content away from notch/home indicator areas. |
| Errors next to action | High | Show validation errors inline near the field/button, not in a toast or alert. |
| Never block paste | Critical | Password, email, phone fields must allow paste. |

### Typography

| Rule | Priority | Details |
|------|----------|---------|
| `text-balance` for headings | Medium | Prevents orphan words in short headings. |
| `text-pretty` for body text | Medium | Better line-breaking for paragraphs. |
| `tabular-nums` for data | Medium | Align numbers in tables, prices, counters. |
| No `letter-spacing` changes | Low | Only adjust if designer explicitly requests it. |

### Layout

| Rule | Priority | Details |
|------|----------|---------|
| Fixed `z-index` scale | High | Use a defined scale (10, 20, 30, 40, 50). Never use arbitrary values like `z-[999]`. |
| `size-*` for square elements | Low | Use Tailwind's `size-8` instead of `w-8 h-8`. |

### Design

| Rule | Priority | Details |
|------|----------|---------|
| No gradients unless requested | Medium | Flat colors by default. Gradients only when the design calls for them. |
| No purple/rainbow gradients | High | The most obvious "AI-generated" tell. Avoid entirely unless specified. |
| No glow effects as primary affordances | Medium | Glow can be decorative but never the primary way to indicate clickability. |
| One accent color per view | Medium | Limit visual noise. One accent for primary actions. |

---

## Accessibility

Targeted fixes for common accessibility violations. Priority order reflects user impact.

### P1: Accessible Names (Critical)

- Every interactive control (`button`, `a`, `input`, `select`) needs an accessible name
- Icon-only buttons: add `aria-label` describing the **action**, not the icon
- Links: text must describe destination, not "click here" or "learn more"
- Images: meaningful `alt` text or `alt=""` for decorative images
- Form inputs: associate with `<label>` via `htmlFor`/`id` or wrap in `<label>`

### P2: Keyboard Access (Critical)

- Never use `<div>` or `<span>` as interactive elements without `role`, `tabIndex`, `onKeyDown`
- All interactive elements must be Tab-reachable in logical order
- Visible focus indicators required (never `outline: none` without replacement)
- `Escape` must close overlays, dropdowns, modals
- Custom components: support expected keyboard patterns (arrow keys for menus, Space for checkboxes)

### P3: Focus Management (Critical)

- Modals: trap focus inside, restore to trigger element on close
- Dialogs: set initial focus to first interactive element or close button
- Route changes (SPA): move focus to main content or page heading
- Dynamic content: focus new content when it appears from user action

### P4: Semantic HTML (High)

- Use native elements: `<button>`, `<a>`, `<nav>`, `<main>`, `<header>`, `<footer>`
- Don't skip heading levels (`h1` → `h3` without `h2`)
- Use `<ul>`/`<ol>` for lists, `<table>` for tabular data
- Landmarks: one `<main>`, `<nav>` for navigation, `<aside>` for sidebars

### P5: Forms and Errors (High)

- Error messages linked via `aria-describedby` to the field
- Required fields: use `required` attribute or `aria-required="true"`
- Invalid fields: set `aria-invalid="true"` when validation fails
- Disabled submit: explain why (tooltip or visible text), don't just grey out

### P6: Live Announcements (Medium-High)

- Status messages: `aria-live="polite"` for non-urgent updates
- Errors: `aria-live="assertive"` for critical failures
- Loading: `aria-busy="true"` on the loading container
- Expandable: `aria-expanded="true/false"` on the trigger element

### P7: Contrast and Visual States (Medium)

- Text contrast: 4.5:1 minimum (3:1 for large text)
- Interactive element contrast: 3:1 against background
- Hover interactions must have keyboard equivalents
- Focus outlines: visible, high-contrast (don't remove without replacement)

### P8: Media and Motion (Low-Medium)

- Images: descriptive `alt` for content images, `alt=""` for decorative
- Videos with speech: provide captions
- Autoplay: never autoplay with sound
- Respect `prefers-reduced-motion`: disable or simplify animations

---

## Metadata

SEO and social sharing metadata rules.

### P1: No Duplicates (Critical)

- Define metadata in **one place** per page (layout OR page, not both)
- No duplicate `<title>`, `<meta name="description">`, `<link rel="canonical">`
- Metadata must be deterministic (no random values, no client-side-only generation)

### P2: Title and Description (High)

- Every page needs a `<title>` — unique, descriptive, under 60 characters
- Consistent title format: `Page Name | Site Name` or `Page Name — Site Name`
- Shareable pages need `<meta name="description">` — under 155 characters

### P3: Canonical and Indexing (High)

- `<link rel="canonical">` must point to the preferred URL
- Use `noindex` only for: private pages, duplicate content, staging/preview
- Trailing slash consistency: canonical URL format must match site convention

### P4: Open Graph (High)

- Shareable pages must have: `og:title`, `og:description`, `og:image`
- `og:image`: absolute URL, at least 1200x630px
- `og:url` must match `canonical`
- Set `twitter:card` to `summary_large_image` when OG image exists

### P5: Icons and Manifest (Medium)

- Include `<link rel="icon">` (cross-browser favicon)
- Include `<link rel="apple-touch-icon">` (180x180)
- Valid `manifest.json` with `name`, `short_name`, `icons`
- Intentional `theme-color` (not default)

### P6: Structured Data (Medium)

- JSON-LD only when content maps to a real schema.org type
- Never invent ratings, reviews, or prices
- One JSON-LD block per page preferred
- Validate with Google's Rich Results Test

### P7: Locale (Low-Medium)

- Set `<html lang="...">` to correct language code
- `og:locale` matches page language
- `hreflang` alternates only when translated pages actually exist

---

## Motion Performance

Animation performance rules based on the browser rendering pipeline.

### Rendering Cost Reference

```
Cheapest → Most Expensive:
  Composite (transform, opacity)
  → Paint (color, border, gradient, filter, mask)
  → Layout (size, position, flex, grid, flow)
```

### P1: Never Patterns (Critical)

- Never interleave DOM reads and writes (causes layout thrashing)
- Never animate layout properties (`width`, `height`, `top`, `left`, `margin`, `padding`) on large surfaces
- Never drive animation from `scrollTop` / scroll event handlers
- Never run `requestAnimationFrame` loops without stop conditions

### P2: Mechanism Selection (Critical)

- Default to `transform` + `opacity` for all animations
- JS animation only when interaction-driven (drag, gesture, physics)
- Paint/layout animation acceptable only on small isolated elements (< 100x100px)
- Prefer degrading technique over removing motion entirely

### P3: Measurement (High)

- Measure DOM once, then animate (FLIP pattern: First, Last, Invert, Play)
- Batch all DOM reads before any writes
- Cache `getBoundingClientRect()` results

### P4: Scroll (High)

- Use CSS `scroll-timeline` / `view-timeline` when browser support allows
- Use `IntersectionObserver` for visibility-triggered animations
- Never poll scroll position with intervals
- Pause off-screen animations

### P5: Paint Properties (Medium-High)

- Paint animations only on small elements
- Don't animate CSS custom properties that resolve to transform/opacity
- Scope animated CSS variables locally (not on `:root`)

### P6: Layer Management (Medium)

- Compositor animation needs layer promotion (`will-change: transform`)
- Use `will-change` temporarily — add before animation, remove after
- Avoid promoting many or very large layers (memory cost)

### P7: Blur and Filters (Medium)

- Keep `blur()` radius <= 8px
- Blur only for short, one-time effects (not continuous)
- Never animate blur on large surfaces
- `backdrop-filter` is expensive — use sparingly, small areas only

### P8: View Transitions (Low)

- Only for navigation-level changes (page transitions)
- Not for interaction-heavy UI (tabs, accordions, cards)
- Size changes in view transitions trigger layout — plan accordingly

---

## Taste

Design taste rules to detect AI-homogeneous patterns and enforce design distinctiveness.
These rules complement the Baseline UI "Design" sub-section with deeper analysis.

**Automation**: Use `scripts/taste-fingerprint.py` for T1-T3 static checks.
T4 and T5 require LLM reasoning over the codebase.

### T1: Distinctiveness (High)

Detect whether the overall design is indistinguishable from typical AI-generated output.

| Rule | Priority | Details |
|------|----------|---------|
| Fingerprint comparison | High | Run `taste-fingerprint.py compare <path>`. Similarity >= 0.7 against any historical fingerprint = WARN. |
| Unique identity signal | High | Design must have at least ONE distinctive element not found in the fingerprint DB: a custom font pairing, non-standard color, or unconventional layout. |
| Template detection | Medium | Identical hero-section → 3-card-grid → CTA footer pattern across 3+ pages = WARN (AI template). |
| Save after review | Low | After a taste audit, save the fingerprint: `taste-fingerprint.py save <path> --project <name>`. |

**Scoring**: 0-100 based on inverse similarity to the closest match in the DB.
- 80-100: Highly distinctive
- 50-79: Moderate distinctiveness
- 0-49: High AI homogeneity — needs design intervention

### T2: Typography (Medium-High)

Detect font choices that signal AI-generated defaults.

| Rule | Priority | Details |
|------|----------|---------|
| AI default fonts | High | Using Inter, Roboto, Arial, Helvetica, system-ui, sans-serif, Open Sans, Lato, Montserrat, or Poppins **without pairing rationale** = WARN. |
| Overused AI fonts | Medium | Using Space Grotesk, Space Mono, DM Sans, or Plus Jakarta Sans = WARN (trendy in AI outputs, already becoming cliche). |
| No custom fonts | High | No `font-family` declarations beyond system defaults = FAIL. Every production design should define at least one intentional font choice. |
| Font pairing quality | Medium | Using a single font for everything (headings + body + mono) = WARN. Good design typically pairs 2-3 fonts with distinct roles. |
| Font loading | Low | Custom fonts without `font-display: swap` or `optional` = WARN (performance + FOUT issue). |

**How to fix**: Provide a **pairing rationale** in a comment or design doc: why this font was chosen, what mood it conveys, and how it differentiates from AI defaults.

### T3: Color (Medium-High)

Detect color palettes that match known AI cliche patterns.

| Rule | Priority | Details |
|------|----------|---------|
| Purple/indigo gradient | High | Colors matching `#7C3AED`, `#4F46E5`, `#6366F1`, `#8B5CF6` on white background = WARN (the single most common AI-generated palette). |
| Blue-purple combo | Medium | `#3B82F6` + `#6366F1` hero section = WARN (second most common AI palette). |
| Pure black/white | Medium | `#000000` + `#ffffff` as only neutral palette = WARN. Consider warm neutrals (`#1a1a2e`, `#f5f0eb`) for personality. |
| No color system | High | Using hardcoded hex values without CSS variables (`--color-*`) or Tailwind config = WARN. Colors must be systematized. |
| Single accent + grey | Medium | One accent color + pure grey neutrals only = WARN. Consider a secondary accent or warm/cool neutral tint. |
| Color count extremes | Low | Fewer than 3 distinct colors = WARN (too monotone). More than 12 = WARN (too chaotic, no system). |

**Good practice**: Define a color system with:
- 1 primary, 1 secondary, 1 accent
- Warm or cool neutral scale (not pure grey)
- Semantic tokens (success, warning, error, info)

### T4: Layout (Medium)

Detect overly predictable, template-like layout structures.

| Rule | Priority | Details |
|------|----------|---------|
| Hero → 3-card → CTA | High | The default AI landing page pattern. If ALL three appear in this exact order = WARN. Break with asymmetric layouts, overlapping elements, or non-standard section ordering. |
| Uniform card grid | Medium | All cards identical size in a symmetric grid (3-col or 4-col) = WARN. Vary card sizes, use masonry, or feature one card prominently. |
| Centered everything | Medium | Every section horizontally centered with identical max-width = WARN. Mix left-aligned, full-bleed, and asymmetric sections. |
| No negative space | Medium | Every section edge-to-edge with uniform padding = WARN. Strategic whitespace creates rhythm and visual hierarchy. |
| Container uniformity | Low | Same `max-w-*` container on every section = WARN. Vary container widths for visual interest. |

**Assessment method**: Read the page/layout component structure. Map the section order and grid patterns.
Score 0-100 based on layout variety (asymmetry, varied container widths, strategic whitespace, non-standard ordering).

### T5: Coherence (Medium)

Check that design elements form a unified system rather than a random collection.

| Rule | Priority | Details |
|------|----------|---------|
| Spacing consistency | High | Spacing values not multiples of a base unit (4px or 8px) = WARN. Spacing must follow a consistent scale. |
| Border radius consistency | High | More than 3 distinct border-radius values = WARN. Define a scale (sm/md/lg) and stick to it. |
| Font scale consistency | Medium | Font sizes not following a type scale (e.g., Major Third 1.25, Perfect Fourth 1.333) = WARN. |
| Color usage consistency | Medium | Same semantic meaning using different colors across components (e.g., "primary" button is blue in one place, green in another) = FAIL. |
| Shadow consistency | Low | More than 3 distinct box-shadow definitions = WARN. Define a shadow scale (sm/md/lg/xl). |
| Animation easing consistency | Low | Different easing functions for similar interactions = WARN. Pick one easing family (e.g., cubic-bezier ease-out) and apply consistently. |

**Assessment method**: Extract design tokens (colors, spacing, radii, shadows, font sizes) across all components.
Score 0-100 based on how many tokens fit a consistent system vs. ad-hoc values.

### Taste Audit Report Format

When reporting taste findings, use this structure:

```
## Taste Audit Summary

**Distinctiveness (T1)**: [score]/100 — [brief assessment]
**Typography (T2)**: [Pass/Warn/Fail] — [findings]
**Color (T3)**: [Pass/Warn/Fail] — [findings]
**Layout (T4)**: [score]/100 — [brief assessment]
**Coherence (T5)**: [score]/100 — [brief assessment]

### Design Fingerprint
- Fonts: [extracted fonts]
- Colors: [extracted palette]
- Layout: [dominant pattern]
- Spacing: [base system]
- Hash: [fingerprint hash]

### Recommendations
1. [Most impactful change to improve taste score]
2. [Second priority]
3. [Third priority]
```
