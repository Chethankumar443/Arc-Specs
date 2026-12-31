# Converge Mode

Post-build verification that ties delivered code and tests back to the locked FR/NFR chain. Planning mode ends at handoff; Converge closes the loop without turning Arc Specs into a build runner.

## Contract

- **Preconditions:** `docs/SPEC.md`, `docs/PLAN.md`, and `docs/DECISIONS.md` exist (Standard or Full). Quick has no documents to converge; say so and offer to check acceptance criteria in chat instead.
- **Read-only on code:** read source, tests, diffs, and docs. Never edit source, tests, or requirements during Converge.
- **Writes only evidence and status:** create or append `docs/EVIDENCE.md`; update `Status` and `Depends on` values in `docs/PLAN.md`; update `Status` and `Evidence` in Full `Phase Gates`; append a change-log row to `docs/DECISIONS.md`. Do not rewrite old rows.
- **Never run commands:** install, build, test, lint, migration, deploy, and server commands stay user-run. Only read-only git commands are allowed by default. Mark anything not reported as `Unverified`.
- **Report drift, do not hide it:** if code or requirements disagree, surface it. Changing scope or requirements goes back through Plan with a new or superseding DEC and a fresh validator run.

## Steps

1. **Load the chain.** Read `docs/SPEC.md`, `docs/PLAN.md`, the last 10 rows of `docs/DECISIONS.md`, and `docs/EVIDENCE.md` if present. Use read-only `git status` / `git diff` plus targeted source reads to see what changed.
2. **Build the coverage matrix.** For each FR/NFR, list its tasks, affected files, mapped tests from `Test Mapping`, and existing evidence. Note requirements with no task or test (validator would flag these) and tasks whose status contradicts the code.
3. **Inspect code and tests.** For each requirement, find concrete implementation evidence (`file:line` or symbol) and check whether the mapped test exists. Record one of:
   - `Observed`: implementation and mapped test are present;
   - `Partial`: some paths implemented or tests missing;
   - `Missing`: no implementation or no test found.
4. **Collect user-reported results.** If the user has not reported command output, give the exact commands from `PLAN.md` (with `docs/TESTING.md` commands for Full) and ask the user to run them and paste the result. Do not mark a test `Pass` or `Fail` from reading code alone.
5. **Write evidence rows.** Append rows to `docs/EVIDENCE.md` using the template in `references/templates.md` section 7:
   - one row per requirement, task, and command; use `EV-xx` IDs that do not already exist;
   - `Observed result` summarizes only what the user reported, factually and briefly;
   - `Result` is `Pass`, `Fail`, or `Unverified`;
   - `Reported at` is `YYYY-MM-DD HH:MM`; for `Unverified`, use the recording time and write the observed result as `Not run`.
   - Keep history append-only: if a user reruns a check, add a new row rather than editing the old one.
6. **Update task status.** For each task, look at all FR/NFR IDs it lists:
   - `Done` only when every linked requirement has passing user-reported evidence and no unresolved failing evidence;
   - `In progress` when some evidence is present but the chain is incomplete;
   - `Blocked` when a failing check, missing dependency, or requirement drift prevents completion;
   - leave `Not started` when nothing has been done.
   Keep dependency rules valid: an `In progress` or `Done` task needs all its `Depends on` tasks `Done`.
7. **Update Full phase gates when present.** Set a gate to `Pass` only when its exit criteria are supported by existing `EV-xx` rows, and cite those IDs in `Evidence`. A `Pass` gate may cite only `Pass` rows; a `Fail` gate must cite at least one `Fail` row. Otherwise use `In progress` or `Not started` with `none - <reason>`. Never mark a gate `Pass` from code reading alone. For the spec-and-architecture-lock gate, record the user-reported validator run as an `EV-xx` row tied to a task and its requirements (for example `T-01`), then cite that row.
8. **Log the verdict.** Append a `LOG-xx` row in `docs/DECISIONS.md` naming the converge result and the governing `DEC-xx` IDs. If evidence exposes requirement drift, add a DEC row that records the drift or supersession before logging.
9. **Ask for validation.** Give the user the validator command and wait for their report:

   ```bash
   python scripts/verify_specs.py --root <project-root> --profile standard --evidence
   python scripts/verify_specs.py --root <project-root> --profile full --evidence --ui --deploy
   ```

   Use only applicable flags and the portable Python command (`py -3` on Windows or `python3` elsewhere if `python` is unavailable). Fix structural issues and ask the user to rerun.

## Code-to-spec drift

Report drift in chat and in the evidence or decision log; do not silently rewrite the spec to match the code.

- **Missing behavior:** a requirement has no implementation or no test. Mark the task `Blocked` or `In progress` and state the gap.
- **Extra behavior:** code adds behavior not in any requirement. Ask whether to drop it or plan it as a change; if accepted, add a DEC and update `SPEC.md`, `PLAN.md`, and tests.
- **Changed behavior:** the implementation contradicts an accepted criterion. Record `Fail` evidence, then either fix the code or supersede the decision and update the spec.
- **Stale test mapping:** the mapped test was renamed, deleted, or no longer checks the requirement. Report `Unverified` until the mapping and test are corrected.

## Chat report

```text
Converge result: <requirements passed / total>, <failing>, <unverified>
Code observations:
- FR-01 -> Observed in src/link.py:42; mapped test exists; user-reported result Pass (EV-01)
- NFR-01 -> Partial; mapped test missing; Unverified
Drift: <none, or the specific mismatches>
Updated: docs/EVIDENCE.md (EV-xx), docs/PLAN.md task statuses, phase gates, LOG-xx
Validator: <command> -> <user-reported result, or "awaiting user report">
Next: <fix list, or proceed with handoff>
```

Never describe the build as complete while required evidence is `Fail` or `Unverified`. State what remains unverified and what the user needs to run.
