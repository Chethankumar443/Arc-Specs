# Arc Specs Templates

Use these headings and table columns exactly. Replace every angle-bracket placeholder and example value before validation. Literal pipes inside table cells must be escaped as `\|`. Fenced code blocks and inline code are skipped by placeholder checks, so code such as `<Button>` or `<T>` is safe; placeholder text in prose or table cells is not.

## 1. `docs/DECISIONS.md`

```markdown
# Decisions

## 1. Original Raw Prompt

- Timestamp: <YYYY-MM-DD HH:MM>
- Raw User Input (redacted if needed):

> <redacted verbatim prompt>

## 2. Converted Structured Specification

- Domain: <API | Web | CLI | AI | other>
- Problem: <precise engineering framing>
- Core capabilities: <short list>

### Assumptions and Open Questions

| ID | Item | Kind | Resolution or revisit trigger |
| :--- | :--- | :--- | :--- |
| AS-01 | <assumption made without asking> | Assumption | <default chosen and why> |
| AS-02 | <gap deferred with the user's agreement> | Deferred | <revisit when this trigger occurs> |

## 3. Glossary and Locked Decisions

### Glossary

| Term | Meaning |
| :--- | :--- |
| <Term> | <single precise definition> |

### Locked Decisions

| ID | Decision | Rationale | Requirements |
| :--- | :--- | :--- | :--- |
| DEC-01 | <locked decision> | <reason and source, if researched> | FR-01 |
| DEC-02 | <decision with no requirement impact> | <reason> | none - no requirement impact |

For a reversal, put `Supersedes DEC-01` in the new decision's Decision cell. Do not edit the old row.

## 4. Change Log

| Entry | Timestamp | Change | Decision |
| :--- | :--- | :--- | :--- |
| LOG-01 | <YYYY-MM-DD HH:MM> | Initial plan generated. | DEC-01 |
```

Assumptions are required and use `AS-xx` IDs with at least two digits. `Kind` is one of `Assumption`, `Clarified`, `Deferred`, or `Open`: use `Clarified` when the user or repository answered, and `Deferred` only with a concrete revisit trigger. A material assumption belongs here or in a DEC row, never only in chat.

## 2. `docs/SPEC.md`

```markdown
# Specification: <Project or Feature>

## Problem and Users

<Problem, affected users, and current pain>

## Goals and Non-Goals

- Goals: <outcomes this change delivers>
- Non-Goals: <explicit exclusions>

## Functional Requirements

| ID | Requirement | Acceptance criterion | Decisions |
| :--- | :--- | :--- | :--- |
| FR-01 | <observable behavior> | <testable pass condition> | DEC-01 |

## Non-Functional and Negative Requirements

| ID | Requirement | Verification | Decisions |
| :--- | :--- | :--- | :--- |
| NFR-01 | <quality, safety, or "must NOT" constraint> | <test, benchmark, or inspection> | DEC-01 |

## Success Measures

<How success will be observed after delivery>
```

Every FR and NFR must link to at least one DEC, and that DEC must link back in its `Requirements` column. Use `FR-xx` and `NFR-xx` with at least two digits.

## 3. `docs/PLAN.md` (Standard and Full)

````markdown
# Plan: <Project or Feature>

## Approach and Architecture

<Chosen approach, key components, data flow, and why simpler alternatives were rejected>

```mermaid
flowchart LR
  User["User"] --> App["Application"]
  App --> Store["Data Store"]
```

## Alternatives and Risks

| Option or risk | Assessment | Decision or mitigation |
| :--- | :--- | :--- |
| <alternative considered> | <tradeoff and why it fits or does not> | <chosen or rejected, with reason> |
| <material risk or failure mode> | <likelihood and impact> | <mitigation, owner, or accepted residual risk> |

## Affected Components and Contracts

<Files/modules changed, API or DTO contracts, and blast-radius notes>

## Contracts and Data Model (optional)

| Contract | Change | Compatibility | Coverage |
| :--- | :--- | :--- | :--- |
| <API, event, schema, or DTO> | <added, changed, removed, or unchanged> | <backward compatible, versioned, or breaking> | <exact test file or command> |

Include this section when a shared API, event, schema, or data model changes. When the heading is present, its table is validated.

## Tasks

| Task | Requirements | Status | Depends on | Files | Verification |
| :--- | :--- | :--- | :--- | :--- | :--- |
| T-01 | FR-01, NFR-01 | Not started | none - first task | `src/example.py`, `tests/test_example.py` | `python -m unittest` |

## Test Mapping

| Requirement | Test | Type |
| :--- | :--- | :--- |
| FR-01 | `tests/test_example.py::test_behavior` | unit |
| NFR-01 | `tests/test_example.py::test_constraint` | unit |

## Rollout and Rollback

<Deployment or handoff steps, health checks, and how to reverse the change>
````

- Every task references at least one existing FR/NFR.
- Status is one of `Not started`, `In progress`, `Blocked`, or `Done`.
- `Depends on` lists `T-xx` IDs or `none - <reason>`. A task marked `In progress` or `Done` requires all dependencies to be `Done`; cycles are rejected.
- Every FR/NFR is covered by at least one task and one test row.
- Reference real or planned test paths and names; the validator does not execute them.
- For brownfield work, include affected components and coupled regression suites in the plan.
- The `Alternatives and Risks` table is required. Record the strongest rejected alternative and at least one material risk; use `references/architecture-review.md` to find them.

### Full only: append to `docs/PLAN.md`

````markdown
## Phase Gates

| Phase | Exit criteria | Status | Evidence |
| :--- | :--- | :--- | :--- |
| 1. Spec and architecture lock | Validator passes with zero issues; decisions and requirements are linked | Not started | none - gate not run yet |
| 2. Core build and unit coverage | Core FR/NFR test rows pass in user-run checks | Not started | none - gate not run yet |
| 3. Integration and regression | `docs/TESTING.md` regression groups pass | Not started | none - gate not run yet |
| 4. Deployment and handover | `docs/DEPLOYMENT.md` checks and rollback are confirmed | Not started | none - gate not run yet |
````

- Status is one of `Not started`, `In progress`, `Pass`, or `Fail`.
- `Pass` and `Fail` require at least one `EV-xx` row in `docs/EVIDENCE.md`; a `Pass` gate may cite only `Pass` evidence, and a `Fail` gate must cite at least one `Fail` row.
- Replace `Not started` only when the user reports the gate result. Do not create a separate `PHASES.md`.

## 4. `docs/TESTING.md` (Full only)

```markdown
# Testing

## Strategy

<Unit, component, contract, integration, and end-to-end scope; what is intentionally not automated>

## Regression Groups

| Change Area | Required Suites |
| :--- | :--- |
| <shared component or contract> | <exact test files or commands> |

## Commands

<Exact lint, typecheck, test, and dead-code commands>
```

The requirement-to-test matrix stays in `PLAN.md`; do not duplicate it here.

## 5. `docs/NAVIGATION.md` (Full with `--ui`, or UI projects)

```markdown
# Navigation

## Routes

| Route | Screen | Guard |
| :--- | :--- | :--- |
| / | Home | None |

## Shared Component Coupling

| Shared Component | Used By | State Source | Regression Suite |
| :--- | :--- | :--- | :--- |
| <Navbar/Search/Modal> | <routes or screens> | <store or provider> | <test file or command> |
```

## 6. `docs/DEPLOYMENT.md` (Full with `--deploy`)

```markdown
# Deployment

## Environments

<Environment names, URLs or placeholders that are not secrets, and configuration source>

## Release Steps

<Build, migration, deploy, and smoke-check sequence>

## Health Checks and Rollback

<Health endpoint, alerts, rollback trigger, and exact rollback steps>

## Handover

<Runbook owner, operational notes, and known limits>
```

Never put real secrets in this file; list variable names and their source only.

## 7. `docs/EVIDENCE.md` (Converge mode)

Created or updated by Converge mode from results the user reports. Use the exact `EV-xx` IDs in Full `Phase Gates`.

```markdown
# Evidence

## Verification Results

| ID | Requirement | Task | Command | Observed result | Result | Reported at |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| EV-01 | FR-01 | T-01 | `python -m unittest` | <short factual summary of the user-reported output> | Pass | <YYYY-MM-DD HH:MM> |
```

- `Requirement` and `Task` must exist, and the task must list every cited requirement.
- `Result` is one of `Pass`, `Fail`, or `Unverified`. Use `Unverified` only for checks the user has not run yet; do not invent observed output.
- `Reported at` is `YYYY-MM-DD HH:MM`. For `Unverified`, use the time the row was recorded.
- Never claim a test passed without the user's reported output.

## 8. `AGENTS.md` (Optional, 100 lines maximum)

```markdown
# Project Agent Rules

## Source of Truth

- Product and acceptance criteria: `docs/SPEC.md`
- Active build plan and tests: `docs/PLAN.md`
- Locked decisions: `docs/DECISIONS.md`
- Load only relevant sections; older decision rows only on request.

## Working Rules

- Restate intent, challenge unclear or wasteful requests, and state assumptions before editing.
- Make the smallest complete change; no unrequested features or dependencies.
- Read the active plan and relevant decisions before editing.
- Start from the first task whose Status is `Not started` and whose dependencies are all `Done`.
- Never cut validation, security, accessibility, or data-loss handling.
- Update tests and docs when behavior or a contract changes.

## Verification

- Commands for the user: <exact commands from PLAN.md>
- Do not run install, build, test, lint, or deploy commands yourself; only read-only git commands are allowed by default.
- Report any check the user has not run as unverified until they report its output.
```

Keep `AGENTS.md` short. Do not copy the full spec, plan, or skill instructions into it. Each core document needs a bullet under `Source of Truth`; routing mentioned elsewhere does not count.

## 9. Optional Repo-Specific Micro-Skill (Full only, on request)

Generate `.agent/skills/add-feature/SKILL.md` only when the user asks for one and their agent supports repo-local skills. Keep it short and repo-specific:

```markdown
---
name: add-feature
description: Add a feature to <repo> using its docs, conventions, and tests.
---

# Add Feature

- Read `AGENTS.md`, `docs/SPEC.md`, `docs/PLAN.md`, and the last 10 rows of `docs/DECISIONS.md`.
- Follow <repo pattern> and <folder convention>.
- Start from the first task whose Status is `Not started` and whose dependencies are all `Done`.
- Update the matching requirement, task, and test row when behavior changes.
- Give the user exact check commands from `docs/PLAN.md`; do not run install, build, or test commands.
```

## 10. Optional Brownfield Archive: `docs/changes/<YYYY-MM-DD>-<slug>/`

The validator ignores `docs/changes/`; archives preserve history without bloating active context. When a completed plan is superseded, move the old `docs/PLAN.md` into the archive folder and write a short `SUMMARY.md`:

```markdown
# Change Summary: <slug>

- Date: <YYYY-MM-DD>
- Profile: <Standard | Full>
- Requirements: <FR/NFR IDs delivered or changed>
- Decisions: <DEC-xx IDs added or superseded>
- Evidence: <EV-xx IDs, or "none - not run">
- Result: <delivered, partially delivered, or abandoned, with the reason>
```

Then write the new active `docs/PLAN.md`, update `docs/SPEC.md` if behavior changed, and append a change-log row in `docs/DECISIONS.md`.
