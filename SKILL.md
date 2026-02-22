---
name: ui-audit
description: >-
  This skill should be used when the user asks to "audit my UI",
  "review accessibility", "check SEO metadata", "fix animation performance",
  "UI 審計", "檢查無障礙", "a11y audit", "metadata check", "動畫效能",
  "review UI quality", mentions UI auditing, or discusses reviewing
  existing frontend code for quality, accessibility, metadata, or
  animation performance issues.
version: 0.1.0
---

# UI Audit

Review and fix existing frontend code across four domains: UI quality baseline,
accessibility, SEO metadata, and animation performance. Complements **frontend-design**
(creation) with focused auditing (review/fix).

## Agent Delegation

Delegate UI analysis to `reviewer` agent. Use `browser` for visual testing.

## Workflow

### Step 1 — Determine Scope

| User Request | Audit Domain | Reference Section |
|-------------|-------------|-------------------|
| "audit my UI" / general review | **All four** — run in sequence | Full audit |
| "check accessibility" / "a11y" | Accessibility only | `audit-rules.md` § Accessibility |
| "check metadata" / "SEO tags" | Metadata only | `audit-rules.md` § Metadata |
| "animation is janky" / "perf" | Motion performance only | `audit-rules.md` § Motion Performance |
| "review UI quality" / "UI slop" | Baseline UI only | `audit-rules.md` § Baseline UI |

When scope is ambiguous, default to a **full audit** across all four domains.

### Step 2 — Read the Target

Read the file(s) or component(s) to audit. For a full-page audit, read:
- The page/layout component
- Key child components referenced in it
- CSS/style files if separate
- `<head>` or metadata configuration

### Step 3 — Apply Rules

Load detailed rules from `references/audit-rules.md` for the relevant domain(s).

For each violation found, report:

```
[Domain] [Priority] Rule: <rule name>
File: <path>:<line>
Issue: <what's wrong>
Fix: <concrete code change>
```

Example:
```
[Accessibility] [Critical] Rule: Accessible Names
File: src/components/IconButton.tsx:14
Issue: <button> with only an <Icon> child has no accessible name
Fix: Add aria-label="Close dialog" to the button element
```

### Step 4 — Prioritize and Report

Group findings by priority, not by domain:

1. **Critical** — Blocks users or breaks functionality (fix immediately)
2. **High** — Significant quality/UX degradation (fix in current sprint)
3. **Medium** — Improvement opportunity (plan for next iteration)
4. **Low** — Polish item (nice to have)

### Step 5 — Apply Fixes (if requested)

When the user asks to fix issues (not just audit):
- Fix Critical and High issues automatically
- Present Medium/Low as suggestions
- Make **minimal, targeted changes** — do not refactor unrelated code
- Do not migrate UI libraries or animation frameworks
- Preserve existing patterns and code style

## Audit Domains Quick Reference

### Baseline UI

Prevent generic "AI-generated" aesthetics. Key rules:
- Use accessible primitives (Radix, React Aria, Base UI) — never mix systems
- `aria-label` on all icon-only buttons
- `h-dvh` not `h-screen`, respect `safe-area-inset`
- No gratuitous gradients, glow effects, or purple/rainbow palettes
- One accent color per view
- `text-balance` for headings, `tabular-nums` for data

### Accessibility

Fix a11y violations by impact priority:
- P1: Accessible names on all interactive elements
- P2: Full keyboard access (Tab, Escape, arrow keys)
- P3: Focus management (traps, restoration, SPA routing)
- P4: Semantic HTML (native elements, heading hierarchy)
- P5: Form errors linked via `aria-describedby`
- P6: Live regions for dynamic content
- P7: Contrast ratios (4.5:1 text, 3:1 interactive)
- P8: Media alt text, captions, `prefers-reduced-motion`

### Metadata

Ensure correct SEO and social sharing metadata:
- P1: No duplicate title/description/canonical tags
- P2: Every page has unique `<title>` under 60 chars
- P3: Canonical URL matches preferred URL format
- P4: OG tags (title, description, image 1200x630) for shareable pages
- P5: Favicon, apple-touch-icon, valid manifest
- P6: JSON-LD only for real schema.org types
- P7: Correct `lang` attribute and `hreflang`

### Motion Performance

Fix animation jank using rendering pipeline awareness:
- P1: Never animate layout props on large surfaces, no read/write interleaving
- P2: Default to `transform` + `opacity` (compositor-only)
- P3: FLIP pattern for layout-like effects, batch DOM reads
- P4: `IntersectionObserver` for scroll, no polling
- P5: Paint animation only on small isolated elements
- P6: `will-change` temporarily, minimize promoted layers
- P7: `blur()` <= 8px, no continuous blur animation

## Tool Boundaries

This skill is a **reviewer**, not a rewriter:
- Make the minimum change needed to fix each issue
- Do not refactor surrounding code
- Do not add libraries or migrate frameworks
- Do not change architecture or patterns
- If a fix requires significant restructuring, flag it as a recommendation instead

## Additional Resources

### Reference Files
- **`references/audit-rules.md`** — Complete rule catalog with priority levels, explanations,
  and fix patterns for all four audit domains. Read when performing a detailed audit.

## Continuous Improvement

This skill evolves with each use. After every invocation:

1. **Reflect** — Identify what worked, what caused friction, and any unexpected issues
2. **Record** — Append a concise lesson to `lessons.md` in this skill's directory
3. **Refine** — When a pattern recurs (2+ times), update SKILL.md directly

### lessons.md Entry Format

```
### YYYY-MM-DD — Brief title
- **Friction**: What went wrong or was suboptimal
- **Fix**: How it was resolved
- **Rule**: Generalizable takeaway for future invocations
```

Accumulated lessons signal when to run `/skill-optimizer` for a deeper structural review.
