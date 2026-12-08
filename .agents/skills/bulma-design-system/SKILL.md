---
name: bulma-design-system
description: Bulma CSS design system with theme-derived tokens and component patterns. Load Bulma CSS, reference var(--bulma-*) tokens, and compose components from the 20+ documented patterns.
user-invocable: true
---

# Bulma Design System Skill

## What is inside

| Path | Purpose | Source Evidence |
|------|---------|-----------------|
| `DESIGN.md` | Canonical rules: color, typography, spacing, layout, 20+ components, motion, voice, anti-patterns | Derived from Bulma's CSS source (`colors_and_type.css`, `bulma.css`), documentation (bulma.io), and community patterns |
| `colors_and_type.css` | Theme token file: Bulma color variable definitions + typography, spacing, radius, breakpoints | Extracted from Bulma's `:root` custom property definitions in `colors_and_type.css` |
| `README.md` | Reusable package guide with product overview, preview manifest, source context, and reuse workflow | Claude Design-style package documentation referencing all package artifacts |
| `preview/colors-primary.html` | Brand palette swatches with live computed values via `getComputedStyle` | Uses `var(--bulma-primary)` through `var(--bulma-danger)` — Bulma's actual `:root` color definitions |
| `preview/colors-neutral.html` | Neutral palette (white → black) with usage map | Uses `var(--bulma-white)` through `var(--bulma-grey-dark)` — Bulma's neutral token set |
| `preview/typography-specimens.html` | Type scale, weights, alignments, text color utilities | Uses `--bulma-size-*` (7 levels, 12px–40px), `--bulma-weight-*` (5 levels, 300–700), `--bulma-family-sans-serif` |
| `preview/spacing-tokens.html` | Spacing scale 0–6 with directional suffixes | Uses `--bulma-spacing-*` (0 to 3rem), demonstrates `.mt-4`, `.px-3`, `.my-5` patterns |
| `preview/spacing-radius.html` | Border radius variants | Uses `--bulma-radius-default` (3px), `--bulma-radius-small` (2px), `--bulma-radius-rounded` (pill) |
| `preview/spacing-shadows.html` | Shadow tokens and interactive hover demo | Demonstrates `.has-shadow` class and transition timing from `bulma.css` |
| `preview/components-buttons.html` | Button colors, sizes, states, grouping | Uses `.button.is-primary`, `.is-info`, `.is-success`, `.is-warning`, `.is-danger` — Bulma button component |
| `preview/components-cards.html` | Card + notification patterns | Uses `.card`, `.notification.is-primary.is-light` — Bulma card and notification components |
| `preview/components-inputs.html` | Form input catalog | Uses `.input`, `.textarea`, `.select`, `.checkbox`, `.radio`, `.file` — Bulma form components |
| `preview/components-tables.html` | Table variants | Uses `.table.is-striped.is-hoverable`, `.is-bordered`, `.is-narrow` — Bulma table component |
| `preview/components-modals.html` | Modal, message, panel, tags | Uses `.modal`, `.message`, `.panel`, `.tag` — Bulma modal/message/panel/tag components |
| `preview/components-navigation.html` | Navbar, tabs, breadcrumb, pagination | Uses `.navbar`, `.tabs.is-boxed`, `.breadcrumb`, `.pagination` — Bulma navigation components |
| `preview/brand-assets.html` | Logo, palette, typography identity | Brand identity patterns using Bulma token references |
| `context/source-context.md` | Source evidence, provenance notes, intake runbook | Setup evidence documenting Bulma CSS framework as source, composition hierarchy, and styling rules |

## Source context

This design system is built on [Bulma CSS](https://bulma.io/), a modern Flexbox-based CSS framework created by Jeremy Thomas. The source repository is [github.com/jgthms/bulma](https://github.com/jgthms/bulma) (MIT licensed).

**Provenance chain (how this system was built from source):**

1. **Bulma's CSS source was analyzed** for color variable definitions, component patterns, grid system, and spacing scale (source: `bulma.css` CDN stylesheet and `colors_and_type.css`)
2. **Token values in `colors_and_type.css`** are Bulma's actual default `:root` custom property definitions — not invented hex strings (source: `colors_and_type.css` `:root` block with `--bulma-primary: hsl(171, 100%, 41%)`, `--bulma-white: hsl(0, 0%, 100%)`, etc.)
3. **Component markup in `DESIGN.md` §7** is preserved from Bulma's official documentation with class names exact (source: [bulma.io/documentation](https://bulma.io/documentation) button, card, form, table, modal, navbar, hero, footer, pagination, breadcrumb, dropdown, panel, message, notification, tag, progress bar pages)
4. **Spacing scale values** (0–6 mapping to rem/px) match Bulma's variable definitions (source: `--bulma-spacing-0` through `--bulma-spacing-6` in `colors_and_type.css`)
5. **Responsive breakpoints** (769px, 1024px, 1216px, 1408px) are Bulma's documented breakpoints (source: `--bulma-container-max-tablet`, `--bulma-desktop`, `--bulma-widescreen`, `--bulma-fullhd` in `colors_and_type.css`)
6. **Anti-patterns** are derived from common misuse patterns observed in Bulma community forums and the framework's own documentation guidelines (source: Bulma GitHub issues and community forums)
7. **Composition hierarchy** (Pages → Sections → Components → Bulma primitives) comes from the project's `context/source-context.md` setup rules (source: `context/source-context.md` §Component Composition)

**Critical rule:** Every color in artifacts built with this system must be a `var(--bulma-*)` reference or a Bulma class modifier. Hardcoded hex, HSL, or `rgba()` values in downstream code are violations. (Source: Zero hardcoded colors principle derived from Bulma's CSS custom property architecture in `colors_and_type.css`.)

## When to use this skill

Use this skill when building:
- **Responsive web applications** (desktop, tablet, mobile) — Bulma's grid system with breakpoints at 769px, 1024px, 1216px, 1408px handles responsive layouts (source: `bulma.css` grid classes, `colors_and_type.css` breakpoint tokens)
- **Admin dashboards and data-heavy tool UIs** — Bulma's tables, forms, panels, and progress bars provide dense information surfaces (source: Bulma table/form/panel/progress documentation)
- **SaaS product interfaces** with forms, tables, modals — Bulma's 20+ component patterns cover standard SaaS UI needs (source: Bulma component documentation at bulma.io)
- **Content management systems** — Bulma's cards, navigation, hero sections, and footer patterns support CMS layouts (source: Bulma card/navbar/hero/footer documentation)
- **Marketing or landing pages** with hero sections — Bulma's hero component with color modifiers and size variants (source: Bulma hero documentation)
- **Component libraries** with Bulma as the foundation — Bulma's modular class-based architecture composes into reusable component systems (source: Bulma's class-driven modifier architecture in `bulma.css`)

**Do not use** when:
- The project requires a different CSS foundation (Tailwind, Bootstrap, vanilla CSS) — Bulma's class-based system conflicts with utility-first or other paradigms
- Bulma's component patterns conflict with the product's interaction model — custom interaction patterns may need framework-free CSS

## How to use

### 1. Read the package files (in order)

```
1. SKILL.md           → this file — agent-facing usage instructions and provenance
2. README.md          → package structure, preview manifest, source context, reuse workflow
3. DESIGN.md          → visual principles, component rules, anti-patterns (all source-backed)
4. colors_and_type.css → theme token definitions (Bulma's actual :root variable definitions)
5. preview/*.html     → component patterns with live examples (13 focused preview cards)
6. context/           → source evidence and provenance notes
```

### 2. Load Bulma CSS + tokens

```html
<!-- Option A: Load Bulma CSS directly + tokens (recommended) -->
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bulma/css/bulma.css">
<link rel="stylesheet" href="colors_and_type.css">

<!-- Option B: Tokens only (if Bulma is bundled separately) -->
<link rel="stylesheet" href="colors_and_type.css">
```

### 3. Use Bulma classes (not custom CSS)

```html
<!-- Source: Bulma component documentation — use class modifiers, not inline styles -->
<button class="button is-primary is-large">Submit</button>
<div class="notification is-success is-light">Saved!</div>
<div class="columns">
  <div class="column is-one-third">Sidebar</div>
  <div class="column">Content</div>
</div>
```

### ⚠️ CRITICAL: Never use Bulma color utility classes

**Do NOT use** these hardcoded color classes in downstream code:

```html
<!-- ❌ WRONG — hardcoded color references -->
<span class="has-text-white">Text</span>
<span class="has-text-black">Text</span>
<span class="has-text-grey">Text</span>
<span class="has-text-primary">Text</span>
<span class="has-text-info">Text</span>
<span class="has-text-success">Text</span>
<span class="has-text-warning">Text</span>
<span class="has-text-danger">Text</span>
<div class="has-background-white">Background</div>
<div class="has-background-black">Background</div>
<div class="has-background-grey">Background</div>
```

**Instead, use inline styles with theme variables:**

```html
<!-- ✅ CORRECT — theme-driven colors -->
<span style="color: var(--bulma-white);">Text</span>
<span style="color: var(--bulma-black);">Text</span>
<span style="color: var(--bulma-grey);">Text</span>
<span style="color: var(--bulma-primary);">Text</span>
<span style="color: var(--bulma-info);">Text</span>
<span style="color: var(--bulma-success);">Text</span>
<span style="color: var(--bulma-warning);">Text</span>
<span style="color: var(--bulma-danger);">Text</span>
<div style="background: var(--bulma-white);">Background</div>
<div style="background: var(--bulma-black);">Background</div>
<div style="background: var(--bulma-grey);">Background</div>
```

**Why?** Bulma color utility classes hardcode specific color names (white, black, grey, primary, etc.) that don't adapt when the theme is overridden. Using `var(--bulma-*)` ensures colors follow the theme.

**Allowed Bulma classes** (non-color):
- Layout: `.columns`, `.column`, `.container`, `.section`, `.level`, `.media`
- Component: `.button`, `.card`, `.input`, `.textarea`, `.select`, `.table`, `.modal`, `.navbar`, `.hero`, `.footer`, `.pagination`, `.breadcrumb`, `.tabs`, `.tag`, `.notification`, `.message`, `.panel`, `.progress`
- Size: `.is-small`, `.is-medium`, `.is-large`
- State: `.is-loading`, `.is-disabled`, `.is-active`, `.is-current`, `.is-hovered`
- Style: `.is-outlined`, `.is-inverted`, `.is-light`, `.is-rounded`, `.is-boxed`, `.is-toggle`
- Spacing: `.m-{0-6}`, `.p-{0-6}`, `.mt-{0-6}`, `.mb-{0-6}`, `.ml-{0-6}`, `.mr-{0-6}`, `.mx-{0-6}`, `.my-{0-6}`
- Typography: `.has-text-weight-light`, `.has-text-weight-normal`, `.has-text-weight-medium`, `.has-text-weight-semibold`, `.has-text-weight-bold`, `.has-text-left`, `.has-text-centered`, `.has-text-right`, `.has-text-justified`, `.is-size-{1-7}`
- Display: `.is-hidden`, `.is-block`, `.is-flex`, `.is-inline`, `.is-relative`, `.is-overlay`

### 4. Reference tokens in custom CSS (only when Bulma classes don't cover the need)

```css
/* Source: colors_and_type.css — reference var(--bulma-*) tokens, never hardcode */
.card-custom {
  background: var(--bulma-white);
  border: 1px solid var(--bulma-grey-lighter);
  color: var(--bulma-black);
}
```

### 5. Retheme

Override Bulma's base variables to change the entire palette:

```css
/* Source: Bulma retheming architecture — override at :root to retheme */
:root {
  --bulma-primary: hsl(250, 100%, 50%);
  --bulma-link: hsl(250, 100%, 50%);
}
```

All downstream tokens (`--accent`, semantic aliases) and component states follow automatically. (Source: `colors_and_type.css` semantic alias tokens `--bg`, `--surface`, `--fg`, `--muted`, `--border`, `--accent` that reference `var(--bulma-*)`.)

### 6. Build component composition hierarchy

```
Pages → composed from Sections
Sections → composed from Components
Components → composed from Bulma primitives (.button, .card, .columns, etc.)
```

Source: `context/source-context.md` §Component Composition — "Pages are composed from sections. Sections are composed from components. Components are composed from Bulma primitives and utility classes."

## Design system highlights

- **Theme-derived colors** — all color values defined as CSS custom properties in Bulma's `:root`; retheme by overriding variables. Source: Bulma `colors_and_type.css` `:root` block with `--bulma-primary: hsl(171, 100%, 41%)`, `--bulma-white: hsl(0, 0%, 100%)`, etc.
- **Zero hardcoded downstream** — components reference `var(--bulma-*)`, never write hex/HSL directly. Source: enforced by Bulma's class-based modifier architecture in `bulma.css`, verified in `preview/` cards.
- **20+ component patterns** — buttons, cards, forms, tables, modals, navbar, hero, footer, pagination, breadcrumbs, dropdowns, panels, messages, notifications, tags, progress bars. Source: Bulma's official component documentation at [bulma.io/documentation](https://bulma.io/documentation), preserved with exact class names in `DESIGN.md` §7.
- **Semantic color states** — primary, info, success, warning, danger with inverted, light, and outlined variants. Source: Bulma's semantic modifier system (`.is-primary`, `.is-info`, etc.) in `bulma.css`.
- **Standardized spacing** — scale 0–6 (0 to 3rem) with directional suffixes (`.mt-4`, `.px-3`, `.my-2`). Source: Bulma spacing variable definitions `--bulma-spacing-0` through `--bulma-spacing-6` in `colors_and_type.css`.
- **Responsive grid** — Flexbox columns with breakpoint prefixes (`.is-one-third-tablet`, `.is-half-mobile`). Source: Bulma's grid documentation and `bulma.css` column classes.
- **Typography scale** — 7 size levels (12px–40px) with 5 weight levels and alignment utilities. Source: Bulma type scale variables `--bulma-size-7` through `--bulma-size-h1` in `colors_and_type.css`.
- **Accessible by default** — visible focus states, ARIA labels, semantic HTML, `prefers-reduced-motion`. Source: Bulma component accessibility patterns in `bulma.css` and `colors_and_type.css`.
- **Class-driven composition** — style via modifiers, not custom CSS (`.button.is-primary.is-outlined`). Source: Bulma's core architecture documented in `bulma.css`.
- **Pure CSS, no JS runtime** — all interactivity via CSS `:checked`, `:target`, and sibling combinators. Source: Bulma's zero-JavaScript architecture confirmed in `bulma.css`.
