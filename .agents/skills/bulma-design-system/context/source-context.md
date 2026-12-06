# Source Context — Bulma Design System

Canonical title: Bulma Design System

## Composition Hierarchy

- **Pages** → composed from sections
- **Sections** → composed from components
- **Components** → composed from Bulma primitives and utility classes
- Extend existing components rather than creating one-off implementations.

## Styling Rules

- Use Bulma CSS as the sole styling foundation.
- Prefer composition over custom styling.
- Use Bulma semantic modifiers (`is-primary`, `is-info`, `is-success`, etc.).
- Use Bulma spacing/layout utilities where available.
- Never hardcode color values — always use `var(--bulma-*)`.
- Never use Bulma color utility classes (`.has-text-white`, `.has-background-black`, etc.).
- Keep custom CSS minimal and design-system scoped.
- No alternative CSS frameworks (Tailwind, Bootstrap, etc.).

## Build Workflow

1. Identify required design-system components.
2. Reuse existing components whenever possible.
3. Implement missing components using Bulma classes.
4. Assemble sections from components, pages from sections.
5. Maintain visual consistency with the design system.

## Source Evidence

- Bulma CSS CDN: `https://cdn.jsdelivr.net/npm/bulma/css/bulma.css`
- Bulma source: https://github.com/jgthms/bulma (MIT)
- Documentation: https://bulma.io/documentation

## Review Contract

- DESIGN.md is the canonical source of truth.
- colors_and_type.css holds reusable CSS custom property tokens.
- README.md and SKILL.md make the system reusable as an Open Design package.
- preview/ contains reviewable HTML cards for typography, color, spacing, components.
- assets/ preserves logos, fonts, icons, and source notes.
- Run the package audit before marking ready: `tools connectors design-system-package-audit --path . --fail-on-warnings`
