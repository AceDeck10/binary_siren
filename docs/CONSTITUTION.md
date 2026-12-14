# Engineering Constitution

**Document ID:** BS-CON-0001
**Status:** Initial

## Purpose

These principles govern binary_siren engineering.

## Principles

1. Specification precedes implementation.
2. Readability, clarity and understandability beat cleverness.
3. Use the simplest solution satisfying the specification.
4. Components have explicit responsibilities and contracts.
5. State ownership and resource lifetimes must be clear.
6. No unexplained behaviour, hidden dependencies or magic.
7. Components must be independently understandable and replaceable.
8. Tests verify specified behaviour.
9. Documentation and implementation remain consistent.
10. Engineering decisions must be discoverable.
11. Speed does not justify unsafe or careless implementation.
12. Process overhead must remain proportional to risk.
13. Working milestones take priority over speculative features.

## Economy of expression

Use the fewest characters that preserve complete meaning.
Add detail when it removes ambiguity or improves understanding.
Remove repetition, filler and unnecessary abstraction.

This applies equally to documentation, code, tests and UI text.

## Code structure

- Make process entry and exit points apparent.
- Keep execution flow traceable.
- Make components intuitively locatable.
- Prefer explicit ownership and control flow.
- Avoid cleverness that increases cognitive load.

## Engineering priority

Correctness and safety are mandatory.
Clarity and maintainability guide implementation.
Delivery speed governs process overhead, not quality.
