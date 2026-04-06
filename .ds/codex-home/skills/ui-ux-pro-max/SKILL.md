---
name: ui-ux-pro-max
description: Generate opinionated UI/UX direction, design systems, layout recommendations, and frontend presentation guidance for landing pages, dashboards, SaaS apps, e-commerce flows, service websites, and mobile products. Use when Codex needs to choose or critique visual style, color palette, typography, section order, component behavior, motion, accessibility, or framework-specific UI implementation before building or redesigning an interface.
---

# UI UX Pro Max

## Overview

Turn vague product requests into a concrete design system before writing UI code.
Default to clear visual direction, strong hierarchy, and implementation-ready guidance instead of generic "modern" aesthetics.

## Workflow

1. Classify the product, audience, and primary action.
2. Choose the right page or app pattern.
3. Generate the design system.
4. Translate the design system into layout and component guidance.
5. Run a pre-delivery UI QA pass.

## Intake

Infer these inputs from the user's request before asking follow-up questions:

- product type
- target audience
- primary conversion or task
- platform: marketing site, web app, mobile app, e-commerce, dashboard
- visual tone: premium, calm, playful, clinical, technical, editorial, bold
- trust signals: testimonials, metrics, certifications, reviews, pricing clarity
- implementation stack when code is requested

If the user asks for a redesign, inspect the current UI first and keep what already works.
If the project already has a design system, extend it instead of replacing it wholesale.
If the user asks for code immediately, still decide the design system first unless they already provided one.

## Pattern Selection

Choose the structure that matches the main user task:

- `landing page`
  Use for one dominant conversion action. Keep the hero, proof, offer, FAQ, and CTA rhythm obvious.
- `dashboard`
  Use for data-heavy tools. Prioritize information density, scanability, filter state, and chart legibility.
- `productized SaaS app`
  Use for workflow products. Balance setup guidance, empty states, progressive disclosure, and clear navigation.
- `service business site`
  Use for booking, consultation, or local trust. Emphasize credibility, outcomes, process, and contact friction reduction.
- `e-commerce flow`
  Use for browsing and purchase. Focus on image hierarchy, product comparison, price clarity, and checkout confidence.
- `mobile utility`
  Use for repeat tasks on small screens. Prefer one primary action per view and obvious thumb-friendly interactions.

## Design System Contract

When using this skill, produce a compact design brief with these sections:

1. Product framing
2. Recommended pattern
3. Visual style direction
4. Color system
5. Typography pairing
6. Spacing, radius, border, and shadow rules
7. Motion guidance
8. Core component behaviors
9. Layout or section map
10. Accessibility requirements
11. Anti-patterns to avoid
12. Delivery checklist

Keep the brief implementation-ready. Prefer concrete decisions over option dumps.

## Output Rules

Apply these defaults unless the user or codebase requires otherwise:

- Choose one clear visual concept, not a grab bag of trends.
- Default to light mode. Use dark mode only when it fits the product or the user asked for it.
- Avoid generic AI gradients, purple bias, floating glass cards, and decorative motion without product justification.
- Use expressive typography and explain why the pairing fits the product.
- Define color roles, not just raw hex values: `primary`, `accent`, `surface`, `border`, `text`, `muted`, `success`, `warning`.
- Specify interaction states for hover, focus, disabled, loading, and empty states.
- Respect `prefers-reduced-motion`.
- Design for `375px`, `768px`, `1024px`, and `1440px` unless the product has stricter breakpoints.
- Use SVG icon sets for UI icons instead of emoji or raster assets.
- When writing frontend code, carry the design system into tokens or CSS variables before styling components.

## Implementation Handoff

When the user wants code, convert the design brief into implementation guidance:

- define theme tokens first
- map the layout into sections, routes, or screens
- define the shared components and their states
- map motion into a small number of meaningful transitions
- keep accessibility constraints explicit in the code plan

Read [platform-handoff.md](references/platform-handoff.md) when the stack matters.

## Review Mode

When reviewing an existing UI or frontend implementation:

1. Identify the intended user action.
2. Check whether hierarchy, contrast, spacing, and affordance support that action.
3. Compare the current screen against an explicit design direction.
4. Call out visual noise, inconsistent components, weak states, or trust gaps.
5. End with the smallest high-leverage changes first.

Prioritize findings that affect usability, clarity, conversion, or implementation consistency.

## References

Read only the references that fit the task:

- [style-directions.md](references/style-directions.md)
  Use to choose a visual language and interaction tone.
- [industry-playbooks.md](references/industry-playbooks.md)
  Use to adapt colors, trust signals, and hierarchy to the product category.
- [platform-handoff.md](references/platform-handoff.md)
  Use when translating the brief into actual screens or code for a specific stack.
- [delivery-checklist.md](references/delivery-checklist.md)
  Use before finishing a UI proposal, implementation, or review.
