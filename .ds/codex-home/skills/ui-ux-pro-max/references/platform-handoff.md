# Platform Handoff

Use this file when the user wants implementation guidance or working frontend code.
Start from the design brief, then map it into tokens, layout primitives, and component states.

## Universal Translation Rules

1. Define color, spacing, radius, border, shadow, and motion tokens first.
2. Keep typography and color decisions centralized.
3. Implement shared states before polishing isolated screens.
4. Treat empty, loading, error, hover, and focus states as first-class.
5. Preserve the existing design system when working inside an established product.

## Landing Page

- Build a clear hero with one dominant CTA.
- Repeat proof and CTA after major persuasion sections.
- Use section pacing: hero, proof, value, details, objection handling, CTA.
- Keep visual novelty concentrated in the hero and section transitions.

## Dashboard Or Web App

- Build layout primitives first: shell, nav, panels, forms, tables, charts.
- Define data visualization rules before chart implementation.
- Keep filters, sorting, and selected state obvious.
- Favor persistent navigation and predictable screen rhythm over art direction.

## Mobile App

- Reduce competing actions per screen.
- Keep thumb-reachable primary actions and bottom navigation predictable.
- Use larger tap targets and clearer state changes than desktop.
- Avoid desktop card density and tiny segmented controls.

## React Or Next.js

- Define tokens in CSS variables or the project's theme layer before components.
- Build a small set of shared primitives: button, input, card, modal, table, badge.
- Keep animation consistent with a short motion scale instead of custom timings everywhere.
- If the project uses Tailwind, map tokens into CSS variables plus semantic utility usage.

## Vue Or Nuxt

- Centralize tokens in a theme file or root CSS variables.
- Use composables or configuration for shared interaction rules rather than one-off component overrides.
- Keep slot-heavy components visually consistent through shared tokens.

## Plain HTML And CSS

- Create a `:root` token layer first.
- Use a small layout system with container, grid, stack, and cluster utilities.
- Keep component selectors semantic and predictable.

## Flutter

- Map the design system into `ColorScheme`, `TextTheme`, and reusable component variants.
- Keep elevation, radius, and spacing consistent across widgets.
- Prefer a few strongly defined surface roles over many near-duplicate colors.

## Review Questions

- Are the tokens coherent enough that new screens will match without guesswork?
- Do shared components encode the intended states and hierarchy?
- Does the implementation still feel like the chosen style direction after responsive changes?
