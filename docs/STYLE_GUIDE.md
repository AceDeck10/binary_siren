# Style Guide

**Document ID:** BS-SG-0001
**Status:** Initial

## Purpose

Defines how binary_siren engineering artifacts are written.

## Documentation

- State requirements before rationale.
- Use objective, precise language.
- Keep one concept per requirement.
- Define terminology and use it consistently.
- Omit repetition and unnecessary explanation.
- Explain behaviour, constraints and failure conditions.
- Keep each document complete and quickly skimmable.
- Add detail whenever it materially improves understanding.

## Writing principles

- WP-001: One concept per statement.
- WP-002: Defined terminology.
- WP-003: Objective engineering language.
- WP-004: Necessary precision.
- WP-005: Minimal adjectives.
- WP-006: Consistent normative language.
- WP-007: Consistent artifact structure.
- WP-008: Engineering before explanation.
- WP-009: Explicit behaviour.
- WP-010: Stable terminology.
- WP-011: Economy of expression.

## Normative terms

| Term | Meaning |
|---|---|
| SHALL | Mandatory |
| SHALL NOT | Prohibited |
| SHOULD | Recommended; deviations need justification |
| MAY | Permitted |

## Source code

- Prefer readable control flow over compact expressions.
- Names communicate purpose.
- Keep files cohesive and navigable.
- Make process boundaries and resource ownership explicit.
- Comments explain intent, not obvious operations.
- Avoid unnecessary indirection and abstraction.
- Keep implementation traceable to specifications.

## Formatting

Target 80 characters per line.
Readability takes precedence over the limit.

## Traceability

Implementation and tests identify their governing specifications.
Record architecture decisions when made.
Update specifications before intentional behaviour changes.

## Product naming

Use **Binary Siren** for the product.
Use `binary_siren` for machine identifiers, paths and code.
Never use the machine identifier as the displayed product name.
