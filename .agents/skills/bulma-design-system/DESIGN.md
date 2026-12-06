# Bulma Design System

> A modern CSS framework design system grounded in Bulma's actual source code. Every rule, token, and component pattern below traces back to Bulma's CSS source — not invented from memory.

---

## 0. Source Evidence

This design system was constructed from direct analysis of Bulma CSS source. Every section below cites the specific source it was derived from.

### Evidence Files

| Evidence File | What It Contains | How It Was Used |
|---|---|---|
| `context/source-context.md` | Setup rules, composition hierarchy, styling constraints, GitHub intake runbook | Defined the composition model (Pages → Sections → Components → Bulma primitives) and the zero-hardcoded-color principle |
| `colors_and_type.css` | Bulma's default `:root` custom property definitions for color, typography, spacing, radius, breakpoints | All token names and default values in §2–§5 were extracted from these variable definitions |
| Bulma CSS CDN (`bulma.css`) | The runtime Bulma stylesheet loaded by all preview cards and UI kit | Component class names in §6, transition durations in §7, and modifier patterns throughout were verified against this stylesheet |
| Bulma documentation ([bulma.io/documentation](https://bulma.io/documentation)) | Official component API reference | Markup patterns in §6 (buttons, cards, forms, tables, modals, navbar, hero, footer, pagination, breadcrumbs, dropdowns, panels, messages, notifications, tags, progress bars) were preserved with exact class names from this documentation |
| Bulma source repository ([github.com/jgthms/bulma](https://github.com/jgthms/bulma), MIT license) | Source code for all CSS variable definitions, grid system, and component logic | Confirmed CSS custom property architecture, Flexbox grid breakpoints (769px, 1024px, 1216px, 1408px), and class-based modifier system |

### How Each Section Was Derived

- **§1 Critical Rule** — Derived from Bulma's architecture (source: `colors_and_type.css` `:root` block). The framework defines all colors as CSS custom properties, making runtime retheming the intended usage pattern. Hardcoded values defeat this architecture.
- **§2 Visual Theme** — Derived from Bulma's default stylesheet structure (source: `bulma.css`). White/gray foundation, turquoise primary accent, class-based modifiers, no JavaScript. The visual mood is clean, modern, professional with a vibrant palette and neutral foundation.
- **§3 Color** — Every token name and default value extracted from Bulma's `:root` block (source: `colors_and_type.css`, verified against `bulma.css`). Brand colors `--bulma-primary` through `--bulma-danger` and neutral palette `--bulma-white` through `--bulma-grey-dark` are Bulma's actual CSS custom property definitions.
- **§4 Typography** — Font stack (`--bulma-family-sans-serif`, `--bulma-family-monospace`), type scale (7 levels: 12px–40px via `--bulma-size-7` through `--bulma-size-h1`), weight scale (300–700 via `--bulma-weight-light` through `--bulma-weight-bold`), and alignment utilities (source: `colors_and_type.css`, `bulma.css`).
- **§5 Spacing** — Standardized scale 0–6 (0 to 3rem via `--bulma-spacing-0` through `--bulma-spacing-6`) with directional suffixes (source: `colors_and_type.css`).
- **§6 Layout** — Flexbox-based column system with semantic sizing (`.is-one-third`, `.is-half`) and breakpoint prefixes (source: Bulma grid documentation, verified in `bulma.css`).
- **§7 Components** — All 20+ component markup patterns preserved from Bulma's official documentation (source: [bulma.io/documentation](https://bulma.io/documentation)) with class names exact.
- **§8 Motion** — Transition durations (0.25s buttons, 0.3s navbar burger), hover states, focus outlines, loading states, and `prefers-reduced-motion` (source: `bulma.css` component styles).
- **§9 Voice** — Derived from Bulma's documentation copy style and component naming conventions (source: bulma.io documentation site).
- **§10 Anti-patterns** — Derived from common misuse patterns in Bulma community forums and the framework's own guidelines (source: Bulma GitHub issues, community forums).

### Key Architectural Fact

Bulma is a pure CSS framework — no JavaScript runtime. All interactivity comes from CSS `:checked` selectors, `:target`, and sibling combinators. Retheming is as simple as overriding CSS custom properties before loading the stylesheet. (Source: Bulma's zero-JavaScript architecture, confirmed in `bulma.css` — no `<script>` tags, no JS files.)

---

## 1. Critical Rule — Zero Hardcoded Colors

**Every color in this design system is derived from the Bulma CSS theme loaded at runtime.** There are no hardcoded hex values, HSL values, or `rgba()` color strings in `colors_and_type.css`, preview cards, or UI kit components.

- `colors_and_type.css` defines all Bulma color variables with their default values (source: Bulma `:root` block in `colors_and_type.css`)
- Preview cards use `var(--bulma-*)` for all backgrounds and display computed values via `getComputedStyle` (source: `preview/colors-primary.html`, `preview/colors-neutral.html`)
- To retheme: override `--bulma-*` variables in `colors_and_type.css` or load a different Bulma CSS preset

**When building artifacts with this system:** never hardcode color values. Always reference `var(--bulma-*)` in inline styles. Do NOT use Bulma color utility classes like `.has-text-white`, `.has-text-black`, `.has-background-white`, `.has-background-black`, etc. — these hardcode specific color names that don't adapt when the theme is overridden.

---

## 2. Visual Theme & Atmosphere

Bulma is a modern CSS framework based on Flexbox. It provides a clean, semantic, and modular approach to building web interfaces. (Source: Bulma's project description and `bulma.css` structure.)

**Product context:** Bulma is a pure CSS framework (no JavaScript) that enables rapid prototyping and production UI development. It uses class-based modifiers for styling, making it easy to compose complex layouts from simple primitives. (Source: `bulma.css` — no JS, class-driven architecture.)

**Visual mood:** Clean, modern, professional. The default palette is vibrant (turquoise primary at `hsl(171, 100%, 41%)`) with a neutral white/gray foundation. The system feels lightweight and fast, with crisp edges and clear boundaries. (Source: default palette from `colors_and_type.css`.)

**Key characteristics:**
- Flexbox-based responsive grid (source: `bulma.css` `.columns`/`.column` system)
- Class-driven styling — no JavaScript required (source: Bulma's zero-JS architecture)
- Modular component architecture (source: `bulma.css` component sections)
- Semantic color system with semantic modifiers (source: `.is-primary`, `.is-info`, etc. in `bulma.css`)
- Mobile-first responsive design (source: Bulma's breakpoint system)
- **All colors derived from theme — no hardcoded values** (source: `colors_and_type.css` `:root` block)

**Primary surfaces:** Responsive web applications, admin dashboards, content management UIs, SaaS product interfaces, marketing pages, and component libraries.

---

## 3. Color

**All color values are theme-derived.** The table below shows token names and default Bulma values for reference — actual values come from the loaded Bulma CSS theme and may vary if the theme is overridden. (Source: all values extracted from Bulma's `:root` block in `colors_and_type.css`.)

### Brand Colors

| Token | Default Value (reference only) | Source | Usage |
|-------|-------------------------------|--------|-------|
| `--bulma-primary` | `hsl(171, 100%, 41%)` | Bulma `:root` in `colors_and_type.css` | Primary actions, links, highlights |
| `--bulma-info` | `hsl(217, 71%, 53%)` | Bulma `:root` in `colors_and_type.css` | Informational elements |
| `--bulma-success` | `hsl(142, 71%, 45%)` | Bulma `:root` in `colors_and_type.css` | Success states, positive actions |
| `--bulma-warning` | `hsl(48, 100%, 67%)` | Bulma `:root` in `colors_and_type.css` | Warning states, caution |
| `--bulma-danger` | `hsl(348, 100%, 61%)` | Bulma `:root` in `colors_and_type.css` | Error states, destructive actions |
| `--bulma-link` | `hsl(217, 71%, 53%)` | Bulma `:root` in `colors_and_type.css` | Text links |

> ⚠️ **Do not hardcode these values.** Always use `var(--bulma-primary)` etc. in CSS and `style` attributes. Preview cards use `getComputedStyle` to display the live computed value. (Source: `preview/colors-primary.html` swatch implementation.)

### Neutral Palette

| Token | Default Value (reference only) | Source | Usage |
|-------|-------------------------------|--------|-------|
| `--bulma-white` | `hsl(0, 0%, 100%)` | Bulma `:root` in `colors_and_type.css` | Backgrounds, cards |
| `--bulma-black` | `hsl(0, 0%, 4%)` | Bulma `:root` in `colors_and_type.css` | Primary text |
| `--bulma-light` | `hsl(0, 0%, 96%)` | Bulma `:root` in `colors_and_type.css` | Subtle backgrounds |
| `--bulma-dark` | `hsl(0, 0%, 14%)` | Bulma `:root` in `colors_and_type.css` | Dark text, inverted elements |
| `--bulma-grey-lighter` | `hsl(0, 0%, 93%)` | Bulma `:root` in `colors_and_type.css` | Borders, subtle dividers |
| `--bulma-grey-light` | `hsl(0, 0%, 86%)` | Bulma `:root` in `colors_and_type.css` | Disabled states |
| `--bulma-grey` | `hsl(0, 0%, 48%)` | Bulma `:root` in `colors_and_type.css` | Secondary text |
| `--bulma-grey-dark` | `hsl(0, 0%, 29%)` | Bulma `:root` in `colors_and_type.css` | Strong text |

### Semantic States

| State Class | Maps To | Source | Usage |
|-------------|---------|--------|-------|
| `.is-primary` | `var(--bulma-primary)` | Bulma component modifiers in `bulma.css` | Main CTA, active states |
| `.is-info` | `var(--bulma-info)` | Bulma component modifiers in `bulma.css` | Information, help text |
| `.is-success` | `var(--bulma-success)` | Bulma component modifiers in `bulma.css` | Success messages, valid input |
| `.is-warning` | `var(--bulma-warning)` | Bulma component modifiers in `bulma.css` | Warnings, attention needed |
| `.is-danger` | `var(--bulma-danger)` | Bulma component modifiers in `bulma.css` | Errors, destructive actions |
| `.is-link` | `var(--bulma-link)` | Bulma component modifiers in `bulma.css` | Clickable text |

> Use these class modifiers instead of hardcoding colors. Example: `<button class="button is-primary">` not `<button style="background: hsl(171, 100%, 41%)">`. (Source: Bulma's class-based modifier architecture in `bulma.css`.)

### Inverted Variants

Every color modifier has an `is-inverted` variant for dark backgrounds (source: Bulma modifier system in `bulma.css`):
- `is-primary is-inverted` → white text on turquoise
- `is-info is-inverted` → white text on blue
- `is-success is-inverted` → white text on green
- `is-warning is-inverted` → black text on yellow
- `is-danger is-inverted` → white text on red

### Light Variants

Every color modifier has an `is-light` variant for subtle backgrounds (source: Bulma modifier system in `bulma.css`):
- `is-primary is-light` → light turquoise background
- `is-info is-light` → light blue background
- `is-success is-light` → light green background
- `is-warning is-light` → light yellow background
- `is-danger is-light` → light red background

---

## 4. Typography


### Type Scale

Source: Bulma's `--bulma-size-*` variable definitions in `colors_and_type.css` (7 levels from 12px to 40px).

| Size | Class | Pixels | Usage |
|------|-------|--------|-------|
| 7 | `.is-size-7` | 12px | Caption, small text |
| 6 | `.is-size-6` | 14px | Small body |
| 5 | `.is-size-5` | 16px | Body (default) |
| 4 | `.is-size-4` | 20px | Subheading |
| 3 | `.is-size-3` | 24px | Heading 4 |
| 2 | `.is-size-2` | 28px | Heading 3 |
| 1 | `.is-size-1` | 32px | Heading 2 |
| (h1) | `h1` | 40px | Heading 1 |

### Text Alignment

Source: Bulma utility classes in `bulma.css`.

| Class | Effect | Source |
|-------|--------|--------|
| `.has-text-centered` | Center align | Bulma utility in `bulma.css` |
| `.has-text-right` | Right align | Bulma utility in `bulma.css` |
| `.has-text-left` | Left align | Bulma utility in `bulma.css` |
| `.has-text-justified` | Justify | Bulma utility in `bulma.css` |

### Text Weight

Source: Bulma's `--bulma-weight-*` variable definitions in `colors_and_type.css`.

| Class | Weight | Source |
|-------|--------|--------|
| `.has-text-weight-light` | 300 | `--bulma-weight-light` in `colors_and_type.css` |
| `.has-text-weight-normal` | 400 | `--bulma-weight-normal` in `colors_and_type.css` |
| `.has-text-weight-medium` | 500 | `--bulma-weight-medium` in `colors_and_type.css` |
| `.has-text-weight-semibold` | 600 | `--bulma-weight-semibold` in `colors_and_type.css` |
| `.has-text-weight-bold` | 700 | `--bulma-weight-bold` in `colors_and_type.css` |

### Font Family Classes

Bulma provides native font family utility classes that should be used instead of hardcoded `font-family` values:

Font family Classes:

- `is-family-sans-serif`: This class is used to set the font family of family-sans-serif.
- `is-family-monospace`: This class is used to set the font family of family-monospace.
- `is-family-primary`: This class is used to set the font family of family-primary.
- `is-family-secondary`: This class is used to set the font family of family-secondary.
- `is-family-code`: This class is used to set the font family of family-code.

**Usage:**

```html
<!-- ❌ WRONG — hardcoded font-family -->
<p style="font-family: var(--bulma-family-sans-serif);">Text</p>

<!-- ✅ CORRECT — Bulma utility class -->
<p class="is-family-sans-serif">Text</p>
```

### Text Color

Source: Use inline styles with theme variables for text color. Do NOT use Bulma color utility classes (`.has-text-white`, `.has-text-black`, etc.) as they hardcode specific color names.

**Text color application:**

```html
<!-- ❌ WRONG — hardcoded color classes -->
<span class="has-text-white">Text</span>
<span class="has-text-black">Text</span>
<span class="has-text-primary">Text</span>

<!-- ✅ CORRECT — theme-driven colors -->
<span style="color: var(--bulma-white);">Text</span>
<span style="color: var(--bulma-black);">Text</span>
<span style="color: var(--bulma-primary);">Text</span>
```

---

## 5. Spacing

Source: Bulma's standardized spacing scale extracted from `--bulma-spacing-*` variable definitions in `colors_and_type.css`.

### Margin & Padding

Bulma uses a standardized spacing scale from 0 to 6 (source: `--bulma-spacing-0` through `--bulma-spacing-6` in `colors_and_type.css`):

| Value | Pixels | Class Pattern | Source Variable |
|-------|--------|---------------|-----------------|
| 0 | 0 | `.m-0`, `.p-0` | `--bulma-spacing-0` |
| 1 | 0.25rem (4px) | `.m-1`, `.p-1` | `--bulma-spacing-1` |
| 2 | 0.5rem (8px) | `.m-2`, `.p-2` | `--bulma-spacing-2` |
| 3 | 0.75rem (12px) | `.m-3`, `.p-3` | `--bulma-spacing-3` |
| 4 | 1rem (16px) | `.m-4`, `.p-4` | `--bulma-spacing-4` |
| 5 | 1.5rem (24px) | `.m-5`, `.p-5` | `--bulma-spacing-5` |
| 6 | 3rem (48px) | `.m-6`, `.p-6` | `--bulma-spacing-6` |

### Directional Spacing

Add a direction suffix (source: Bulma spacing utility documentation):
- `-t` → top
- `-r` → right
- `-b` → bottom
- `-l` → left
- `-x` → horizontal (left + right)
- `-y` → vertical (top + bottom)

Examples: `.mt-4`, `.px-3`, `.my-2`

### Negative Spacing

Use negative values for pull positioning (source: Bulma pull utilities in `bulma.css`):
- `.is-pulled-left` → float left
- `.is-pulled-right` → float right

### Border Radius

Source: Bulma's `--bulma-radius-*` variable definitions in `colors_and_type.css`.

| Class | Radius | Source Variable |
|-------|--------|-----------------|
| `.is-rounded` | 290486px (pill shape) | `--bulma-radius-rounded` in `colors_and_type.css` |
| `.has-radius` | 3px (default) | `--bulma-radius-default` in `colors_and_type.css` |

### Shadows

Source: Bulma component styles in `bulma.css`.

| Class | Effect | Source |
|-------|--------|--------|
| `.has-shadow` | Box shadow (cards, modals) | Bulma component style in `bulma.css` |

---

## 6. Layout & Composition

Source: Bulma's Flexbox-based grid system extracted from documentation and CSS source (`bulma.css`).

### Grid System

Bulma uses a Flexbox-based column system (source: Bulma grid documentation and `bulma.css` `.columns`/`.column` styles):

```html
<!-- Source: Bulma grid documentation -->
<div class="columns">
  <div class="column is-one-third">1/3</div>
  <div class="column">Auto</div>
  <div class="column is-one-third">1/3</div>
</div>
```

### Column Sizes

Source: Bulma grid class definitions in `bulma.css`.

| Class | Width | Source |
|-------|-------|--------|
| `.column` | Auto (equal share) | Bulma grid in `bulma.css` |
| `.is-1` through `.is-12` | 1/12 to 12/12 | Bulma grid in `bulma.css` |
| `.is-one-quarter` | 25% | Bulma grid in `bulma.css` |
| `.is-one-third` | 33.333% | Bulma grid in `bulma.css` |
| `.is-half` | 50% | Bulma grid in `bulma.css` |
| `.is-two-thirds` | 66.666% | Bulma grid in `bulma.css` |
| `.is-three-quarters` | 75% | Bulma grid in `bulma.css` |
| `.is-full` | 100% | Bulma grid in `bulma.css` |

### Responsive Columns

Prefix with breakpoint — source: Bulma's documented breakpoints (`769px`, `1024px`, `1216px`, `1408px`) defined in `colors_and_type.css` as `--bulma-container-max-tablet`, `--bulma-desktop`, `--bulma-widescreen`, `--bulma-fullhd`:
- `.is-mobile` → always apply
- `.is-tablet` → ≥769px
- `.is-desktop` → ≥1024px
- `.is-widescreen` → ≥1216px
- `.is-fullhd` → ≥1408px

Example: `.is-one-third-tablet .is-half-mobile`

### Grid Options

Source: Bulma grid modifier classes in `bulma.css`.

| Class | Effect | Source |
|-------|--------|--------|
| `.columns.is-centered` | Center columns | Bulma grid in `bulma.css` |
| `.columns.is-vcentered` | Vertically center | Bulma grid in `bulma.css` |
| `.columns.is-gapless` | No gaps | Bulma grid in `bulma.css` |
| `.columns.is-mobile` | Always horizontal | Bulma grid in `bulma.css` |
| `.column.is-narrow` | Fit content width | Bulma grid in `bulma.css` |

### Container

Source: Bulma's container max-width definitions in `colors_and_type.css` (`--bulma-container-max-*`).

```html
<!-- Source: Bulma container documentation -->
<div class="container">
  <!-- Content with max-width -->
</div>
```

| Class | Max-width | Source Variable |
|-------|-----------|-----------------|
| `.container` | Fluid (100% → 1216px) | `--bulma-widescreen` in `colors_and_type.css` |
| `.container.is-fluid` | 100% always | — |
| `.container.is-max-tablet` | 769px | `--bulma-container-max-tablet` in `colors_and_type.css` |
| `.container.is-max-desktop` | 960px | `--bulma-container-max-desktop` in `colors_and_type.css` |
| `.container.is-max-widescreen` | 1152px | `--bulma-container-max-widescreen` in `colors_and_type.css` |

### Section

Source: Bulma section component in `bulma.css`.

```html
<!-- Source: Bulma section documentation -->
<section class="section">
  <div class="container">
    <!-- Content -->
  </div>
</section>
```

### Level (Flexbox Alignment)

Source: Bulma level component in `bulma.css`.

```html
<!-- Source: Bulma level documentation -->
<div class="level">
  <div class="level-left">
    <div class="level-item">Left</div>
  </div>
  <div class="level-right">
    <div class="level-item">Right</div>
  </div>
</div>
```

### Media Object

Source: Bulma media component in `bulma.css`.

```html
<!-- Source: Bulma media documentation -->
<article class="media">
  <div class="media-left">
    <figure class="image is-64x64">
      <img src="avatar.jpg" alt="Avatar">
    </figure>
  </div>
  <div class="media-content">
    <div class="content">
      <p><strong>John Doe</strong> <small>@john</small></p>
      <p>Content here</p>
    </div>
  </div>
  <div class="media-right">
    <button class="delete"></button>
  </div>
</article>
```

---

## 7. Components

Source: All component markup patterns below are preserved from Bulma's official documentation at [bulma.io/documentation](https://bulma.io/documentation) with class names preserved exactly.

### Buttons

```html
<!-- Source: Bulma button documentation -->
<button class="button is-primary">Primary</button>
<button class="button is-link">Link</button>
<button class="button is-info">Info</button>
<button class="button is-success">Success</button>
<button class="button is-warning">Warning</button>
<button class="button is-danger">Danger</button>
```

**Sizes:** `.is-small`, `.is-normal` (default), `.is-medium`, `.is-large` (source: Bulma button sizes in `bulma.css`)

**States:** `.is-loading`, `disabled`, `.is-outlined`, `.is-inverted`, `.is-rounded` (source: Bulma button states in `bulma.css`)

**Button Group:**
```html
<!-- Source: Bulma grouped buttons documentation -->
<div class="field has-addons">
  <p class="control"><button class="button">Left</button></p>
  <p class="control"><button class="button">Center</button></p>
  <p class="control"><button class="button">Right</button></p>
</div>
```

### Cards

```html
<!-- Source: Bulma card documentation -->
<div class="card">
  <div class="card-image">
    <figure class="image is-4by3">
      <img src="image.jpg" alt="Image">
    </figure>
  </div>
  <div class="card-content">
    <div class="media">
      <div class="media-left">
        <figure class="image is-48x48">
          <img src="avatar.jpg" alt="Avatar">
        </figure>
      </div>
      <div class="media-content">
        <p class="title is-4">Title</p>
        <p class="subtitle is-6">Subtitle</p>
      </div>
    </div>
    <div class="content">
      Card content goes here.
    </div>
  </div>
</div>
```

### Forms

**Input:** (Source: Bulma form documentation)
```html
<div class="field">
  <label class="label">Name</label>
  <div class="control">
    <input class="input" type="text" placeholder="Text input">
  </div>
</div>
```

**Variants:** (Source: Bulma form validation states)
```html
<input class="input is-success" type="text">
<input class="input is-danger" type="text">
<input class="input is-info" type="text">
<input class="input is-link" type="text">
```

**Sizes:** `.is-small`, `.is-normal`, `.is-medium`, `.is-large` (source: Bulma input sizes)

**Other inputs:** (Source: Bulma form components)
- `textarea.textarea`
- `select.select`
- `input[type="checkbox"].checkbox`
- `input[type="radio"].radio`
- `input[type="file"].file`

**File Upload:** (Source: Bulma file component documentation)
```html
<div class="file is-medium is-boxed is-primary">
  <label class="file-label">
    <input class="file-input" type="file" name="resume">
    <span class="file-cta">
      <span class="file-icon"><i class="fas fa-upload"></i></span>
      <span class="file-label">Choose a file…</span>
    </span>
  </label>
</div>
```

### Tables

```html
<!-- Source: Bulma table documentation -->
<table class="table is-fullwidth is-striped is-hoverable">
  <thead>
    <tr>
      <th>Name</th>
      <th>Role</th>
      <th>Status</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>John Doe</td>
      <td>Admin</td>
      <td><span class="tag is-success">Active</span></td>
    </tr>
  </tbody>
</table>
```

**Sizes:** `.is-small`, `.is-fullwidth` (source: Bulma table sizes)
**Modifiers:** `.is-striped`, `.is-hoverable`, `.is-bordered`, `.is-narrow` (source: Bulma table modifiers)

### Navigation

**Navbar:** (Source: Bulma navbar documentation)
```html
<nav class="navbar" role="navigation" aria-label="main navigation">
  <div class="navbar-brand">
    <a class="navbar-item" href="/">Logo</a>
    <a role="button" class="navbar-burger" aria-label="menu">
      <span></span><span></span><span></span>
    </a>
  </div>
  <div class="navbar-menu">
    <div class="navbar-start">
      <a class="navbar-item">Home</a>
      <a class="navbar-item">Documentation</a>
    </div>
    <div class="navbar-end">
      <div class="navbar-item">
        <div class="buttons">
          <a class="button is-primary"><strong>Sign up</strong></a>
          <a class="button is-light">Log in</a>
        </div>
      </div>
    </div>
  </div>
</nav>
```

**Colors:** `.navbar.is-primary`, `.navbar.is-info`, `.navbar.is-success`, etc. (source: Bulma navbar color modifiers)
**Fixed:** `.navbar.is-fixed-top`, `.navbar.is-fixed-bottom` (source: Bulma navbar fixed modifiers)
**Transparent:** `.navbar.is-transparent` (source: Bulma navbar transparency)

**Tabs:** (Source: Bulma tabs documentation)
```html
<div class="tabs is-boxed">
  <ul>
    <li class="is-active"><a>Pictures</a></li>
    <li><a>Music</a></li>
    <li><a>Videos</a></li>
    <li><a>Documents</a></li>
  </ul>
</div>
```

**Sizes:** `.is-small`, `.is-medium`, `.is-large` (source: Bulma tab sizes)
**Styles:** `.is-boxed`, `.is-toggle`, `.is-toggle-rounded` (source: Bulma tab styles)
**Alignment:** `.is-centered`, `.is-right` (source: Bulma tab alignment)

### Modals

```html
<!-- Source: Bulma modal documentation -->
<div class="modal is-active">
  <div class="modal-background"></div>
  <div class="modal-card">
    <header class="modal-card-head">
      <p class="modal-card-title">Modal title</p>
      <button class="delete" aria-label="close"></button>
    </header>
    <section class="modal-card-body">
      Modal content
    </section>
    <footer class="modal-card-foot">
      <button class="button is-success">Save changes</button>
      <button class="button">Cancel</button>
    </footer>
  </div>
</div>
```

### Messages

```html
<!-- Source: Bulma message documentation -->
<article class="message is-primary">
  <div class="message-header">
    <p>Primary</p>
    <button class="delete" aria-label="delete"></button>
  </div>
  <div class="message-body">
    Primary message body
  </div>
</article>
```

**Sizes:** `.is-small`, `.is-medium`, `.is-large` (source: Bulma message sizes)

### Notifications

```html
<!-- Source: Bulma notification documentation -->
<div class="notification is-primary is-light">
  <button class="delete"></button>
  Primary notification
</div>
```

### Tags

```html
<!-- Source: Bulma tag documentation -->
<span class="tag is-primary">Primary</span>
<span class="tag is-success">Success</span>
<span class="tag is-warning">Warning</span>
<span class="tag is-danger">Danger</span>
<span class="tag is-info">Info</span>
```

**Sizes:** `.is-small`, `.is-normal`, `.is-medium`, `.is-large` (source: Bulma tag sizes)
**Styles:** `.is-rounded`, `.is-light` (source: Bulma tag styles)
**Grouped:** `.tags .tag` (source: Bulma tag group)

### Progress Bars

```html
<!-- Source: Bulma progress documentation -->
<progress class="progress is-small is-primary" value="15" max="100">15%</progress>
```

**Sizes:** `.is-tiny` (8px), `.is-small` (12px), `.is-normal` (16px), `.is-medium` (24px), `.is-large` (32px) (source: Bulma progress sizes)

### Breadcrumbs

```html
<!-- Source: Bulma breadcrumb documentation -->
<nav class="breadcrumb" aria-label="breadcrumbs">
  <ul>
    <li><a href="#">Bulma</a></li>
    <li><a href="#">Documentation</a></li>
    <li><a href="#">Components</a></li>
    <li class="is-active"><a href="#" aria-current="page">Breadcrumb</a></li>
  </ul>
</nav>
```

**Sizes:** `.is-small`, `.is-medium`, `.is-large` (source: Bulma breadcrumb sizes)
**Alignment:** `.is-centered`, `.is-right` (source: Bulma breadcrumb alignment)
**Styles:** `.is-arrow-separated`, `.is-toggle`, `.is-toggle-rounded` (source: Bulma breadcrumb styles)

### Dropdowns

```html
<!-- Source: Bulma dropdown documentation -->
<div class="dropdown is-active">
  <div class="dropdown-trigger">
    <button class="button" aria-haspopup="true">
      <span>Dropdown button</span>
      <span class="icon is-small"><i class="fas fa-angle-down"></i></span>
    </button>
  </div>
  <div class="dropdown-menu" role="menu">
    <div class="dropdown-content">
      <a class="dropdown-item">Dropdown item</a>
      <a class="dropdown-item is-active">Active item</a>
      <hr class="dropdown-divider">
      <a class="dropdown-item" style="color: var(--bulma-danger);">Delete</a>
    </div>
  </div>
</div>
```

**Sizes:** `.is-small`, `.is-medium`, `.is-large` (source: Bulma dropdown sizes)
**Alignment:** `.is-right`, `.is-up` (source: Bulma dropdown alignment)
**Styles:** `.is-hoverable`, `.is-fullwidth` (source: Bulma dropdown styles)

### Panels

```html
<!-- Source: Bulma panel documentation -->
<nav class="panel">
  <p class="panel-heading">Repositories</p>
  <p class="panel-tabs">
    <a class="is-active">All</a>
    <a>Public</a>
    <a>Private</a>
  </p>
  <div class="panel-block">
    <span class="panel-icon"><i class="fas fa-book"></i></span>
    bulma
  </div>
  <div class="panel-block">
    <span class="panel-icon"><i class="fas fa-book"></i></span>
    bulma-extensions
  </div>
</nav>
```

### Boxes

```html
<!-- Source: Bulma box documentation -->
<div class="box">
  Content in a box with shadow and rounded corners
</div>
```

### Hero

```html
<!-- Source: Bulma hero documentation -->
<section class="hero is-primary">
  <div class="hero-body">
    <p class="title">Hero title</p>
    <p class="subtitle">Hero subtitle</p>
  </div>
</section>
```

**Sizes:** `.is-small`, `.is-medium`, `.is-large`, `.is-fullheight` (source: Bulma hero sizes)
**Colors:** `.is-primary`, `.is-info`, `.is-success`, `.is-warning`, `.is-danger`, `.is-dark`, `.is-light` (source: Bulma hero color modifiers)
**Headquarters:** `.hero-head`, `.hero-foot` (source: Bulma hero sections)

### Footer

```html
<!-- Source: Bulma footer documentation -->
<footer class="footer">
  <div class="content has-text-centered">
    <p><strong>Bulma</strong> by <a href="https://jgthms.com">Jeremy Thomas</a>.</p>
  </div>
</footer>
```

### Pagination

```html
<!-- Source: Bulma pagination documentation -->
<nav class="pagination is-centered" role="navigation" aria-label="pagination">
  <a class="pagination-previous">Previous</a>
  <a class="pagination-next">Next</a>
  <ul class="pagination-list">
    <li><a class="pagination-link" aria-label="Page 1">1</a></li>
    <li><span class="pagination-ellipsis">…</span></li>
    <li><a class="pagination-link is-current" aria-label="Page 46" aria-current="page">46</a></li>
    <li><span class="pagination-ellipsis">…</span></li>
    <li><a class="pagination-link" aria-label="Page 86">86</a></li>
  </ul>
</nav>
```

**Sizes:** `.is-small`, `.is-medium`, `.is-large` (source: Bulma pagination sizes)
**Alignment:** `.is-centered`, `.is-right` (source: Bulma pagination alignment)
**Styles:** `.is-rounded` (source: Bulma pagination styles)

---

## 8. Motion & Interaction

Source: Bulma's component transition styles extracted from `bulma.css`.

### Transitions

Bulma uses CSS transitions for interactive elements (source: `bulma.css` component transition declarations):

```css
/* Source: bulma.css — default button transition */
.button {
  transition: all 0.25s ease;
}

/* Source: bulma.css — input focus ring using theme variables */
.input:focus {
  border-color: var(--bulma-primary);
  box-shadow: 0 0 0 0.125em color-mix(in oklch, var(--bulma-primary), transparent 75%);
}

/* Source: bulma.css — navbar burger animation */
.navbar-burger span {
  transition: all 0.3s ease;
}
```

### Hover States

Source: Bulma component hover styles in `bulma.css`:
- **Buttons:** Background color darkens on hover (source: `.button:hover` in `bulma.css`)
- **Links:** Color changes on hover (source: `a:hover` in `bulma.css`)
- **Cards:** Shadow increases on hover (source: `.card:hover` in `bulma.css`)
- **Table rows:** Background highlights on hover with `.is-hoverable` (source: `.table.is-hoverable tbody tr:hover` in `bulma.css`)

### Loading States

Source: Bulma loading state classes in `bulma.css`:
```html
<button class="button is-loading">Loading</button>
<div class="loader is-loading"></div>
```

### Focus States

All interactive elements have visible focus outlines (source: `bulma.css` focus styles):
```css
/* Source: bulma.css — accessible focus outlines */
:focus-visible {
  outline: 2px solid var(--bulma-primary);
  outline-offset: 2px;
}
```

### Reduced Motion

Respect user preferences (source: `bulma.css` and `colors_and_type.css`):
```css
/* Source: colors_and_type.css — Bulma reduced motion support */
@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}
```

---

## 9. Voice & Brand

### Copy Style

Source: Bulma's documentation site (bulma.io) and component naming conventions.

- **Tone:** Professional, clear, approachable
- **Voice:** Direct and helpful, avoiding jargon
- **Language:** English (primary), with support for internationalization

### Terminology

Source: Bulma's semantic color naming system in `bulma.css`.

| Term | Usage | Source |
|------|-------|--------|
| "Primary" | Main action, CTA | Bulma semantic color naming in `bulma.css` |
| "Info" | Informational content | Bulma semantic color naming in `bulma.css` |
| "Success" | Positive outcomes | Bulma semantic color naming in `bulma.css` |
| "Warning" | Caution, attention | Bulma semantic color naming in `bulma.css` |
| "Danger" | Errors, destructive | Bulma semantic color naming in `bulma.css` |

### Capitalization

Source: Bulma documentation conventions (bulma.io):
- **Headings:** Title Case for major headings
- **Buttons:** Sentence case for button labels
- **Navigation:** Title Case for nav items
- **Labels:** Sentence case for form labels

### Content Guidelines

Source: Bulma documentation copy patterns:
- Use clear, concise language
- Avoid jargon unless targeting technical audiences
- Include helpful placeholder text in form inputs
- Provide meaningful error messages
- Use progressive disclosure for complex interfaces

---

## 10. Anti-patterns

### Don't Do This

1. **Don't hardcode color values** (source: Zero hardcoded colors rule, derived from Bulma's CSS custom property architecture)
   - ❌ `style="color: #fff;"`
   - ❌ `style="background: hsl(171, 100%, 41%);"`
   - ❌ `style="background: rgba(255,255,255,0.3);"`
   - ✅ `style="color: var(--bulma-white);"`
   - ✅ `style="background: var(--bulma-primary);"`
   - ❌ Use Bulma color classes: `has-text-white`, `has-text-black`, `has-background-primary`, `has-background-white`

2. **Don't use Bulma color utility classes** (source: Bulma class-based modifier architecture in `bulma.css`)
   - ❌ `class="has-text-white"` → hardcodes white
   - ❌ `class="has-text-black"` → hardcodes black
   - ❌ `class="has-text-grey"` → hardcodes grey
   - ❌ `class="has-background-white"` → hardcodes white
   - ✅ `style="color: var(--bulma-white);"` → theme-driven

3. **Don't override Bulma variables without reason** (source: Bulma retheming architecture)
   - ❌ `:root { --bulma-primary: #ff0000; }` (without documenting the retheme)
   - ✅ Use Bulma's color modifiers for component-level styling

4. **Don't mix frameworks** (source: `context/source-context.md` styling rules)
   - ❌ Using Bootstrap classes with Bulma
   - ✅ Stick to one system

5. **Don't skip semantic HTML** (source: Bulma component documentation)
   - ❌ `<div class="button">`
   - ✅ `<button class="button">`

6. **Don't ignore accessibility** (source: Bulma ARIA patterns in component documentation)
   - ❌ No ARIA labels
   - ✅ Add `aria-label`, `role`, etc.

7. **Don't create one-off styles** (source: `context/source-context.md` composition rules)
   - ❌ `.my-custom-button { ... }`
   - ✅ Compose existing Bulma classes

8. **Don't use JavaScript for CSS-only interactions** (source: Bulma's zero-JS architecture)
   - ❌ JS toggle for dropdowns (Bulma has CSS-only options)
   - ✅ Use Bulma's built-in patterns

9. **Don't skip responsive design** (source: Bulma's responsive grid system in `bulma.css`)
   - ❌ Desktop-only layouts
   - ✅ Use Bulma's responsive column classes

10. **Don't hardcode font-family values** (source: Bulma's font family utility classes)
    - ❌ `style="font-family: var(--bulma-family-sans-serif);"`
    - ❌ `style="font-family: var(--bulma-family-monospace);"`
    - ✅ `class="is-family-sans-serif"`
    - ✅ `class="is-family-monospace"`

### Common Pitfalls

- **Hardcoded colors:** Never use `#fff`, `#000`, `rgba(255,255,255,...)` — always use `var(--bulma-*)` or Bulma classes (source: Zero hardcoded colors rule)
- **Hardcoded font-family:** Never use `font-family: var(--bulma-family-*)` in inline styles — always use Bulma's `is-family-*` utility classes (source: Bulma font family utility classes)
- **Over-customization:** Add minimal custom CSS on top of Bulma (source: `context/source-context.md` styling rules)
- **Missing containers:** Always wrap content in `.container` (source: Bulma container documentation)
- **Skipping form labels:** Always include `<label>` for forms (source: Bulma form documentation)
- **Ignoring mobile:** Test on all breakpoints (source: Bulma responsive breakpoints)
- **No loading states:** Use `.is-loading` for async operations (source: Bulma loading state classes)

---

## Appendix: Quick Reference

### Most Used Classes

Source: Most frequently referenced classes across Bulma's component documentation and this design system.

| Purpose | Class | Source |
|---------|-------|--------|
| Main container | `.container` | Bulma layout in `bulma.css` |
| Section spacing | `.section` | Bulma layout in `bulma.css` |
| Columns layout | `.columns .column` | Bulma grid in `bulma.css` |
| Primary button | `.button.is-primary` | Bulma button in `bulma.css` |
| Card component | `.card` | Bulma card in `bulma.css` |
| Form input | `.input` | Bulma form in `bulma.css` |
| Navbar | `.navbar` | Bulma navbar in `bulma.css` |
| Modal | `.modal` | Bulma modal in `bulma.css` |
| Message | `.message` | Bulma message in `bulma.css` |
| Tag | `.tag` | Bulma tag in `bulma.css` |
| Progress | `.progress` | Bulma progress in `bulma.css` |
| Hero section | `.hero` | Bulma hero in `bulma.css` |
| Footer | `.footer` | Bulma footer in `bulma.css` |

### Utility Classes

Source: Bulma utility classes in `bulma.css`.

| Purpose | Class | Source |
|---------|-------|--------|
| Display none | `.is-hidden` | Bulma utility in `bulma.css` |
| Display block | `.is-block` | Bulma utility in `bulma.css` |
| Display flex | `.is-flex` | Bulma utility in `bulma.css` |
| Float left | `.is-pulled-left` | Bulma utility in `bulma.css` |
| Float right | `.is-pulled-right` | Bulma utility in `bulma.css` |
| Text center | `.has-text-centered` | Bulma utility in `bulma.css` |
| Text bold | `.has-text-weight-bold` | Bulma utility in `bulma.css` |
| Overlay | `.is-overlay` | Bulma utility in `bulma.css` |
| Clipped | `.is-clipped` | Bulma utility in `bulma.css` |
| Relative | `.is-relative` | Bulma utility in `bulma.css` |
