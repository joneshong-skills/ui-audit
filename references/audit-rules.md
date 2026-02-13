# UI Audit Rules — Detailed Reference

Comprehensive rules for each audit domain. Each rule includes priority (Critical/High/Medium/Low),
the problem it prevents, and a concrete fix pattern.

---

## Table of Contents

- [Baseline UI](#baseline-ui)
- [Accessibility](#accessibility)
- [Metadata](#metadata)
- [Motion Performance](#motion-performance)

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
