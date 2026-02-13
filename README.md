# UI Audit

Review and fix existing frontend code across four domains: UI quality baseline, accessibility, SEO metadata, and animation performance.

## Overview

This skill systematically audits frontend code to identify and fix quality issues. It complements frontend design (creation) with focused auditing (review/fix).

## Audit Domains

### Baseline UI
- Use accessible primitives (Radix, React Aria, Base UI)
- `aria-label` on all icon-only buttons
- `h-dvh` not `h-screen`, respect `safe-area-inset`
- No gratuitous gradients, glow effects, or purple/rainbow palettes
- One accent color per view
- `text-balance` for headings, `tabular-nums` for data

### Accessibility

Fix a11y violations by impact priority:
- **P1**: Accessible names on all interactive elements
- **P2**: Full keyboard access (Tab, Escape, arrow keys)
- **P3**: Focus management (traps, restoration, SPA routing)
- **P4**: Semantic HTML (native elements, heading hierarchy)
- **P5**: Form errors linked via `aria-describedby`
- **P6**: Live regions for dynamic content
- **P7**: Contrast ratios (4.5:1 text, 3:1 interactive)
- **P8**: Media alt text, captions, `prefers-reduced-motion`

### Metadata

Ensure correct SEO and social sharing metadata:
- **P1**: No duplicate title/description/canonical tags
- **P2**: Every page has unique `<title>` under 60 chars
- **P3**: Canonical URL matches preferred URL format
- **P4**: OG tags (title, description, image 1200x630)
- **P5**: Favicon, apple-touch-icon, valid manifest
- **P6**: JSON-LD only for real schema.org types
- **P7**: Correct `lang` attribute and `hreflang`

### Motion Performance

Fix animation jank using rendering pipeline awareness:
- **P1**: Never animate layout props on large surfaces
- **P2**: Default to `transform` + `opacity` (compositor-only)
- **P3**: FLIP pattern for layout-like effects
- **P4**: `IntersectionObserver` for scroll, no polling
- **P5**: Paint animation only on small isolated elements
- **P6**: `will-change` temporarily, minimize promoted layers
- **P7**: `blur()` <= 8px, no continuous blur animation

## Workflow

1. **Determine Scope** - Full audit or specific domain
2. **Read Target** - Files and components to audit
3. **Apply Rules** - Check for violations
4. **Prioritize and Report** - Group by Critical/High/Medium/Low
5. **Apply Fixes** (if requested) - Fix Critical and High issues automatically

## Tool Boundaries

This skill is a **reviewer**, not a rewriter:
- Make the minimum change needed to fix each issue
- Do not refactor surrounding code
- Do not add libraries or migrate frameworks
- If a fix requires significant restructuring, flag it as a recommendation

## Quick Start

```
/ui-audit                # Full audit of target
/ui-audit --accessibility  # Accessibility only
/ui-audit --metadata       # Metadata only
/ui-audit --performance    # Motion performance only
```

---

**Version:** 0.1.0
**Tools:** Browser tools for live page audits, code reading for static analysis
**License:** Standard usage rights
