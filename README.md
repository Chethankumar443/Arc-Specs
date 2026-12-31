# Arc Specs v2.3

Right-sized project and feature planning with a decision ledger, explicit assumptions, real table-based traceability, deterministic verification, critical architecture review, and an evidence-backed converge loop.

**Author:** [Chethan Kumar Jagadish Ulavi](https://github.com/Chethankumar443)

Arc Specs is a portable agent skill. It handles small projects and small changes in chat without documents, turns larger ideas into the smallest useful set of planning documents with verified traceability, hands work to a normal coding workflow, and can later check delivered work against the locked spec using user-reported evidence. The agent does not run your build or test commands for you; optional packaging includes an installer, a user-installed pre-commit hook, CI for this repository, and installable plugin packages for the required core skill, a cloud-session edition, and opt-in companion integrations.

## When to use it

Use Arc Specs when you want to:

- handle a small project or small change quickly, with no documentation overhead;
- turn a rough larger project or feature idea into a spec, architecture review, and build plan;
- be grilled when there are genuine doubts that need clarification;
- assess an idea for feasibility or a go/no-go decision before committing;
- check built work against the spec and record evidence without fake "verified" claims;
- run an audit or diff/PR review;
- keep decisions, assumptions, requirements, tasks, and tests traceable across sessions.

Do not use it for ordinary coding, debugging, or general code review.

## Profiles

| Profile | When | Required artifacts |
| :--- | :--- | :--- |
| Quick | **Default for small projects, bug fixes, and small changes**: one small app/script/CLI or a few related files; no high-risk triggers; acceptance checks fit in a few lines; reversible | None; chat-only refined scope and acceptance checks |
| Standard | Docs, spec, or traceability requested; one team spans multiple sessions or agents; multiple components; or a shared contract/data model changes | `docs/DECISIONS.md`, `docs/SPEC.md`, `docs/PLAN.md`; optional `AGENTS.md` |
| Full | Money, permissions, privacy, safety, regulated data; multi-consumer migration; multiple teams or parallel agents; or a long-lived production system where deployment and rollback matter | Standard plus `docs/TESTING.md`; `docs/NAVIGATION.md` for UI; `docs/DEPLOYMENT.md` for deployment; `Phase Gates` in `PLAN.md` |

Start with **Quick**. Move to **Standard** only when a Standard trigger applies or documentation is requested. **Full** requires a Full trigger; a user saying "just do it quick" does not silence a real high-risk trigger - explain the risk and let the user decide.

## Quick path

For a small project or small change, the agent does **not** run the Standard/Full planning pipeline:

- no docs, templates, validator, `find-skills`, Mermaid, or phase gates;
- answers in chat with a 1-2 sentence refined intent, key assumptions, and acceptance checks, or makes the smallest complete change;
- asks up to 3 questions in one batch only when a genuine blocking doubt remains, with a recommended default and "You decide".

## Modes

| Mode | Writes | Purpose |
| :--- | :--- | :--- |
| Quick | Nothing | Chat-only scope, acceptance checks, or smallest complete change for small work |
| Plan | Profile artifacts | Standard/Full spec, architecture review, plan, decisions, and user-run validation |
| Grill | Nothing | Opt-in exhaustive clarification interview in numbered batches |
| Assess | Nothing | Read-only, timeboxed feasibility or go/no-go assessment |
| Converge | `docs/EVIDENCE.md`, statuses, log row | Tie delivered code/tests to FR/NFR using user-reported results |
| Audit | Nothing by default | Repo audit, using `ponytail-audit` when installed |
| Review | Nothing by default | Diff/PR review, using `ponytail-review` when installed |

### Assess mode

Trigger it with an explicit assess / feasibility / research-spike / go/no-go request. It reads the repository and at most a few authoritative sources, compares 2-4 options including "do nothing / reuse" when viable, separates evidence from assumptions, and ends with **Go**, **Clarify**, or **No-go**, the recommendation, risks, and the next path. It writes no docs and runs no commands. See `references/assess.md`.

### Converge mode

After implementation, Converge compares code and tests against the locked FR/NFR chain:

- reads source, tests, diffs, and docs; never edits code, tests, or requirements;
- records `docs/EVIDENCE.md` only from user-reported command output - no invented passes;
- reports code observations (`Observed`, `Partial`, `Missing`) separately from test results (`Pass`, `Fail`, `Unverified`);
- updates task status and Full phase gates only when evidence supports it;
- reports requirement drift, appends a change-log row, and asks the user to run the validator with `--evidence`.

A task is `Done` only when every linked FR/NFR has passing user-reported evidence. A Full gate is `Pass` only when it cites `Pass` evidence rows. See `references/converge.md`.

### Brownfield changes

Arc Specs uses living specs plus optional plan archives, not per-change delta folders. For an existing repo:

1. Archive a completed or superseded plan to `docs/changes/<YYYY-MM-DD>-<slug>/PLAN.md` with a short `SUMMARY.md` when the user wants history. The validator ignores `docs/changes/`.
2. Update the affected sections of the active `docs/SPEC.md`, keeping unaffected IDs stable.
3. Replace the active `docs/PLAN.md` with the new change plan, including affected contracts and coupled regression suites.
4. Append decisions to `docs/DECISIONS.md`; mark reversals with `Supersedes DEC-xx` instead of editing old rows.
5. Keep `docs/EVIDENCE.md` append-only.

## Grill mode

Grill is **doubt-driven, not automatic**:

- On a normal task, the agent asks only genuine blocking questions in one batch: up to 3 for Quick, up to 5 for Standard/Full.
- Full exhaustive Grill is opt-in: say **"grill me"**, **"grill this idea"**, **"don't assume - clarify first"**, or invoke `/grill`.

The opt-in full interview:

- reads the repository first so it does not ask facts that can be discovered;
- asks every material doubt in numbered batches of up to 8 questions across scope, behavior, data/contracts, architecture, UX/accessibility, security/privacy, failure/recovery, rollout, and success criteria;
- each question includes why it matters, 2-3 options, a recommended default, and "You decide" or "Defer";
- never fills an unanswered gap silently: unanswered items become explicit assumptions with a default and rationale, or deferred items with a revisit trigger;
- ends with `Confirmed`, `Assumptions (delegated)`, `Deferred`, `Still blocking`, and a recommendation to proceed to Plan or Build;
- writes no files and starts no implementation until you agree.

If you proceed to Plan mode, confirmed answers become locked `DEC-xx` rows and the remaining assumptions, deferred items, and clarified facts become `AS-xx` rows in the assumptions table. For any AI agent or IDE that does not load skills, `references/grill.md` ends with a copy-paste portable prompt.

## Command policy

Arc Specs controls commands so the user stays in charge of their environment:

- The agent **never runs** install, build, test, lint, migration, deploy, or server commands. It prints the exact commands, why they matter, and the expected result for you to run.
- Only read-only git commands are allowed by default: `git status`, `git diff`, `git log`, `git show`, `git branch --show-current`.
- Mutating or destructive git commands (`add`, `commit`, `checkout`, `reset`, `clean`, `rebase`, `push`) require explicit user instruction.
- The bundled `verify_specs.py` is run by the user unless they explicitly allow the agent to run it. If you install the optional pre-commit hook, it runs the validator automatically when you commit; the hook is opt-in and is never installed by the agent unless you ask.
- Checks that the user has not run are reported as **unverified** until the user reports the output.

## What a Standard/Full planning run produces

1. **Frame** - read-only recon, conditional research, and at most one batch of genuine blocking questions. Material assumptions go into the assumptions table.
2. **Architecture review** - apply `references/architecture-review.md`; record the chosen design, strongest rejected alternatives, and material risks.
3. **Plan** - write only the selected profile's artifacts using `references/templates.md`, including assumptions, alternatives/risks, task status/dependencies, and optional contracts.
4. **Verify** - give the user the validator command, fix reported issues, and ask the user to rerun until it passes.
5. **Handoff** - give the coding workflow a compact read/start/verify/do-not block. The start point is the first task with `Status` = `Not started` whose dependencies are all `Done`.
6. **Converge (later, optional)** - after build, record user-reported evidence, update statuses/gates if supported, report drift.

There is no per-message logging, no `MEMORY.md`, no `PHASES.md`, no `IMPLEMENTATION.md`, and no `SKILLS_MANIFEST.md`. `docs/DECISIONS.md` records decisions, assumptions, scope or contract changes, gates, and verdicts only. Full phase gates live in `docs/PLAN.md`.

## Feature coverage

| Feature | Where it lives |
| :--- | :--- |
| Senior architect mandate: Raw-to-Pro, challenge assumptions, decision rules | `SKILL.md`, all paths including Quick; `AGENTS.md` template |
| Full docs workflow | Standard/Full: `SPEC.md`, `PLAN.md`, `DECISIONS.md`, plus Full-only docs |
| Structured assumptions and open questions | `AS-xx` table in `DECISIONS.md`; validated |
| Architecture review checklist | `references/architecture-review.md`; `Alternatives and Risks` table required in `PLAN.md`; optional `Contracts and Data Model` table |
| Task status and dependency tracking | `Tasks` table columns `Status` and `Depends on`; validated, drives handoff |
| Grill gate | Doubt-driven one-batch questions; full exhaustive interview via `references/grill.md` |
| Assess / research-spike mode | `references/assess.md`; chat-only Go / Clarify / No-go |
| Converge and evidence-backed phase gates | `references/converge.md`; `docs/EVIDENCE.md`; Full `Phase Gates` Evidence column |
| Brownfield evolution | Living spec updates, `Supersedes`, optional `docs/changes/` plan archive |
| Live research and verification | Standard/Full when external facts matter |
| `find-skills` lookup | Standard/Full after stack lock; user approves before any install |
| Deterministic `verify_specs.py` | Standard/Full, user-run validator; optional `.arc-specs.json` |
| Ponytail suite | Build handoff, audit, and review; inline fallback when absent |
| `AGENTS.md` and context-rot protection | Optional Standard/Full; bullet routing to docs; last 10 decision rows by default |
| Phase gates / 4-phase rubric | `Phase Gates` table in Full `docs/PLAN.md` with evidence binding |
| Repo-specific micro-skill | Optional Full extra on request via `references/templates.md` |
| Behavior evals | `evals/scenarios.md` and `evals/rubric.md` |
| Author | Chethan Kumar Jagadish Ulavi (`LICENSE`, `README.md`, plugin manifests) |
| License | MIT in `LICENSE` |
| Plugins | `plugins/` with required (`arc-specs`), cloud (`arc-specs-cloud`), and integration (`arc-specs-ponytail`, `arc-specs-find-skills`, `arc-specs-prompt-translator`) packages; Claude Code and Codex marketplaces |
| Installer | `scripts/install.py` copies the skill package and can add the optional Git hook |
| Plugin builder | `scripts/build_plugins.py` generates and verifies the plugin packages and marketplaces |
| Pre-commit hook | `hooks/pre-commit` validates docs before commit when the three core docs exist |
| CI | `.github/workflows/ci.yml` runs validator, installer, plugin, and hook tests on Linux, macOS, and Windows |

## Optional project config

Place `.arc-specs.json` at the project root. It never replaces built-in docs and never installs anything.

```json
{
  "agents_line_limit": 100,
  "extra_docs": [
    {
      "path": "docs/THREAT_MODEL.md",
      "headings": ["Threats", "Mitigations"],
      "profiles": ["standard", "full"]
    }
  ]
}
```

- `agents_line_limit`: positive integer overriding the 100-line `AGENTS.md` budget.
- `extra_docs`: project or organisation documents required for the listed profiles (`standard` and/or `full`). Each `path` must stay inside the project root, be unique, and not collide with a built-in Arc Specs document. Optional `headings` must appear as level-2 sections in order; placeholders are scanned. An organisation preset is simply a committed `.arc-specs.json` plus its extra document templates in the repository template.
- Unknown keys, duplicate paths, invalid JSON, path traversal, and drive-qualified paths fail with `CONFIG-INVALID`.

## Install, plugins, hooks, and tool adapters

### Plugins

This repository is also a plugin marketplace catalog. It ships five installable plugins, each a portable Agent Plugins 1.1.0 package under `plugins/` with a Claude Code manifest at `.claude-plugin/plugin.json`:

| Plugin | Role | What it adds | Requires |
| :--- | :--- | :--- | :--- |
| `arc-specs` | Required (core) | The complete Arc Specs skill: references, validator, installer, hook template, tests, and evals | Nothing |
| `arc-specs-cloud` | Cloud | A cloud/remote-session edition of the skill with explicit Cloud Session Rules and no assumptions about local installs, hooks, or user configuration | `arc-specs` |
| `arc-specs-ponytail` | Integration | Routing for build handoff, audits, and reviews to installed Ponytail companions (`ponytail`, `ponytail-audit`, `ponytail-review`, `ponytail-task-to-pr`), with inline fallbacks | `arc-specs` |
| `arc-specs-find-skills` | Integration | One post-stack-lock `find-skills` lookup that shows up to three skills in chat; the user decides whether to install anything | `arc-specs` |
| `arc-specs-prompt-translator` | Integration | Uses the installed `prompt-translator` skill for Raw-to-Pro translation while Arc Specs assumptions, traceability, and command policy stay authoritative | `arc-specs` |

Claude Code, run from the folder that contains this `arc-specs/` checkout (replace `./arc-specs` with the published `owner/repo` once hosted):

```bash
claude plugin marketplace add ./arc-specs
claude plugin install arc-specs@arc-specs
# Optional add-ons (each declares arc-specs as a dependency)
claude plugin install arc-specs-cloud@arc-specs
claude plugin install arc-specs-ponytail@arc-specs
claude plugin install arc-specs-find-skills@arc-specs
claude plugin install arc-specs-prompt-translator@arc-specs
```

Inside an interactive Claude Code session, the same actions are available as `/plugin marketplace add ./arc-specs` and `/plugin install <plugin>@arc-specs`; choose project scope in the plugin UI when you want the plugin only for one project.

Codex: add the catalog with `codex plugin marketplace add ./arc-specs` (from the same folder), then install the plugins you want from the Plugins Directory in a supported Codex client. The Codex catalog is `.agents/plugins/marketplace.json`.

Other Agent Plugins-compatible clients can load `plugins/<name>/` directly (root `plugin.json` plus `skills/`). No plugin package contains an MCP server, remote endpoint, credential request, or automatic hook.

Plugin boundaries:

- Plugins never install hooks, skills, or dependencies automatically. The pre-commit hook remains an opt-in installer action.
- Integration plugins bundle routing only. They do not bundle or install `ponytail*`, `find-skills`, or `prompt-translator`; when a companion is absent, Arc Specs uses its inline fallback instead of blocking.
- `arc-specs-cloud` and the integration plugins declare `arc-specs` in their Claude Code manifest `dependencies`. Agent Plugins clients without dependency resolution should install `plugins/arc-specs` first or alongside them.
- `arc-specs-cloud` keeps the same router, profiles, command policy, and validator as the core skill, but never assumes local user config, hooks, or an installer and never writes outside the repository workspace.
- `plugins/`, `.claude-plugin/marketplace.json`, and `.agents/plugins/marketplace.json` are generated by `scripts/build_plugins.py` from the skill sources. Run `python scripts/build_plugins.py` after changing the skill, and `python scripts/build_plugins.py --check` to verify the packages are in sync.
- Marketplace manifests use author `Chethan Kumar Jagadish Ulavi`. No remote repository or homepage URL is claimed in the manifests; add your published URL to `scripts/build_plugins.py` and rebuild after hosting.

### Installer

`scripts/install.py` copies the complete skill package (`SKILL.md`, `README.md`, `LICENSE`, `references/`, `scripts/`, `tests/`, `evals/`, and `hooks/`) into a skills directory. It requires Python 3.10+ and uses only the standard library. It does not install third-party dependencies or modify project docs.

```bash
# User scope for Claude Code (~/.claude/skills/arc-specs)
python scripts/install.py --agent claude

# Project scope for Claude Code (./.claude/skills/arc-specs)
python scripts/install.py --agent claude --scope project

# Any agent with a skills directory (installs to DIR/arc-specs)
python scripts/install.py --skills-dir ~/.config/opencode/skills

# Exact destination, or update an existing install
python scripts/install.py --dest ./tools/skills/arc-specs --force

# Also install the optional pre-commit hook in a Git repository
python scripts/install.py --agent claude --hook .

# Preview without writing anything
python scripts/install.py --agent claude --hook . --dry-run
```

- Use `py -3` on Windows or `python3` elsewhere when `python` is unavailable.
- Choose exactly one of `--agent`, `--skills-dir`, or `--dest`. `--scope` is valid only with `--agent`.
- The installer stages a copy and swaps it into place. It refuses filesystem roots, your home directory, the current directory, the source package, and any non-empty directory that is not an existing Arc Specs install.
- Updating an existing install requires `--force`; files removed upstream are removed from the install. `--dry-run` writes nothing.
- Run the installer yourself or explicitly ask the agent to run it. It is never invoked automatically.

### Pre-commit hook

`hooks/pre-commit` is optional. The installer copies it to the repository's Git hooks directory and embeds the absolute validator path.

```bash
python scripts/install.py --agent claude --hook /path/to/project
```

- It runs only when `docs/DECISIONS.md`, `docs/SPEC.md`, and `docs/PLAN.md` all exist; otherwise it exits `0`.
- It infers `standard` or `full` from `docs/TESTING.md` and adds `--ui`, `--deploy`, and `--evidence` when those docs exist.
- It uses `ARC_SPECS_VALIDATOR` when set, otherwise the embedded validator path. If that file is missing, it falls back to `<project>/scripts/verify_specs.py`.
- It tries `python3`, `python`, and `py -3`, requiring Python 3.10+. If none is available it warns and allows the commit.
- A foreign `pre-commit` hook is left untouched unless `--force` is passed. With `--force`, the old hook is backed up as `pre-commit.arc-specs-backup` (or a numbered name) before replacement. Re-running updates a managed hook without `--force`.
- Bypass with `git commit --no-verify` when committing an intentional work-in-progress docs state.
- On Windows, Git for Windows runs the hook through its bundled shell. The hook never installs anything and never runs application build, test, lint, migration, deploy, or server commands.

See [`hooks/README.md`](hooks/README.md) for manual install and environment-variable details.

### Tool adapters

Copy this `arc-specs/` folder into the skills directory your agent uses (for example `.claude/skills/arc-specs/` or the equivalent for your tool), or use the installer. Then ask the agent to use `arc-specs`, or invoke it explicitly if your agent supports skill commands. For agents that read `AGENTS.md` instead of skills, keep `AGENTS.md` as the canonical entry point and reference the docs and validator from it. Adapters stay thin: no generated tool-specific rule copies are added; hooks and CI are opt-in additions only.

Optional skills are not installed automatically:

- **`find-skills`** - after the stack is locked for Standard or Full, Arc Specs runs one targeted lookup and shows at most three relevant skills in chat with install commands. The user chooses; nothing is installed automatically and no `SKILLS_MANIFEST.md` is written. It is skipped for Quick, when the stack is already covered, or when unavailable.
- **`ponytail`** - used during build handoff in `full` mode (or the user's chosen intensity).
- **`ponytail-audit`** - used for repo audits and phase-gate cleanup.
- **`ponytail-review`** - used for diff/PR reviews through connected callers and tests.
- **`ponytail-task-to-pr`** - used only when its task-to-PR workflow fits the request.

When an optional skill is absent, Arc Specs uses its short inline fallback instead of blocking or installing anything.

## Validator

Requires Python 3.10 or newer; uses only the standard library. The user runs it unless they explicitly allow the agent to run local read-only checks.

```bash
python scripts/verify_specs.py --root <project-root> --profile standard
python scripts/verify_specs.py --root <project-root> --profile standard --evidence
python scripts/verify_specs.py --root <project-root> --profile full --ui --deploy
python scripts/verify_specs.py --root <project-root> --profile full --ui --deploy --evidence
```

Use only applicable flags. If `python` is unavailable on Windows, try `py -3`; on other systems, try `python3`.

Exit codes:

- `0` - validation passed.
- `1` - validation issues found; each issue prints a rule ID, file, line, problem, and suggested action.
- `2` - invalid usage or project root.

### What it verifies

- Required files for the selected profile, optional flags, and configured `extra_docs`.
- Exact level-2 heading order and uniqueness in each generated document.
- Required prose sections are not empty (for example Problem, Goals, Success Measures, Approach, Rollout).
- Assumptions table (`AS-xx`, kind, resolution/revisit trigger) in `DECISIONS.md`.
- Locked decision IDs and symmetric `DEC <-> FR/NFR` links.
- Functional and non-functional requirement IDs, duplicates, and dangling or wrong-type references.
- `Alternatives and Risks` table in `PLAN.md`.
- Optional `Contracts and Data Model` table whenever that heading is present.
- `Tasks`: valid statuses (`Not started`, `In progress`, `Blocked`, `Done`), dependencies (`T-xx` or `none - <reason>`), unknown/self/cycle dependencies, and dependency status consistency.
- Every FR/NFR is covered by at least one task and one test mapping row.
- `EVIDENCE.md` (when present or `--evidence`): IDs, requirement/task links, task-requirement match, result enum, timestamp, and unknown references.
- Change Log: entries, timestamps, and real `DEC-xx` references (no unresolved or unknown DEC IDs).
- Full profile: `Phase Gates` section, exactly four rows, status enum, and `Pass`/`Fail` evidence binding (existing `EV-xx` rows with matching results).
- Placeholders in prose and table values (including `TBD`, `TODO` stubs, `<Project Name>`, `[FILL IN ...]`, `DEC-xx`, `YYYY-MM-DD`). Fenced code blocks and inline code are skipped, and the raw prompt in `DECISIONS.md` section 1 is excluded.
- `AGENTS.md` line budget and bullet routing to `SPEC.md`, `PLAN.md`, and `DECISIONS.md` under `Source of Truth`.
- `.arc-specs.json`: allowed keys, types, paths, duplicates, and reserved-path collisions.
- Unclosed code fences and unquoted Mermaid node labels containing parentheses or colons.

### What it does not verify

- whether the architecture, requirements, or decisions are correct;
- whether requirements are complete or the alternatives are genuinely the best ones;
- whether referenced test files exist or pass;
- whether deployment steps actually work;
- full Mermaid rendering (use `mmdc` separately if needed).

Exit code `0` means the documents are structurally traceable, not that the plan is good or the build is done. Converge mode and user-reported evidence cover the delivery gap.

## Evals

`evals/` contains a behavioral eval suite for the skill, separate from validator unit tests:

- `evals/scenarios.md` - 14 fixed scenarios (Quick, Standard, Full, brownfield, handoff, Grill, Assess, Converge, safety, fallback);
- `evals/rubric.md` - six scored dimensions (`0-2` each), hard fails, comparison protocol, and report template.

This is a manual or harness-driven protocol, not an automated benchmark. No eval results are claimed yet.

## Repository layout

```text
arc-specs/
├── SKILL.md                          # Router, profiles, quick path, mode contracts, command policy
├── README.md
├── LICENSE                           # MIT
├── .agents/
│   └── plugins/
│       └── marketplace.json          # Generated Codex plugin catalog
├── .claude-plugin/
│   └── marketplace.json              # Generated Claude Code plugin catalog
├── .github/
│   └── workflows/
│       └── ci.yml                    # Unit tests matrix + plugin check + installer smoke test
├── plugins/                          # Generated installable plugin packages
│   ├── README.md                     # Plugin index and rebuild commands
│   ├── arc-specs/                    # Required core plugin
│   ├── arc-specs-cloud/              # Cloud-session plugin
│   ├── arc-specs-ponytail/           # Integration: Ponytail suite
│   ├── arc-specs-find-skills/        # Integration: find-skills
│   └── arc-specs-prompt-translator/  # Integration: prompt-translator
├── references/
│   ├── architecture-review.md        # Critical review checklist, alternatives/risks guidance
│   ├── assess.md                     # Read-only feasibility / go-no-go mode
│   ├── converge.md                   # Post-build evidence convergence and drift handling
│   ├── grill.md                      # Doubt-driven + opt-in exhaustive clarification + portable prompt
│   ├── workflow.md                   # Standard/Full workflow, logging, modes, config, fallbacks
│   └── templates.md                  # Exact document and table templates
├── scripts/
│   ├── verify_specs.py               # Profile-aware structural validator
│   ├── install.py                    # Skill installer + optional pre-commit hook installer
│   └── build_plugins.py              # Plugin package and marketplace generator/checker
├── hooks/
│   ├── pre-commit                    # Optional user-installed hook
│   └── README.md                     # Hook behavior and manual install
├── tests/
│   ├── test_verify_specs.py          # Validator unittest suite
│   ├── test_install.py               # Installer and hook unittest suite
│   └── test_plugins.py               # Plugin manifest, payload, and marketplace suite
└── evals/
    ├── README.md                     # How the behavioral evals work
    ├── scenarios.md                  # Fixed scenario prompts and expectations
    └── rubric.md                     # Scoring, hard fails, comparison protocol
```

The installer does not copy `.github/`, `.claude-plugin/`, `.agents/`, or `plugins/` into the installed skill package; CI and plugin marketplace catalogs stay in this repository. The plugin packages embed a copy of the skill payload built from the same source list.

## Run the tests

From this `arc-specs/` directory:

```bash
python -m unittest discover -s tests -v
```

If `python` is unavailable, use `py -3 -m unittest discover -s tests -v` on Windows or `python3 -m unittest discover -s tests -v` elsewhere. The suite covers valid Standard and Full projects, task status/dependencies, assumptions, prose content, alternatives/risks, optional contracts, testing/navigation tables, evidence and phase gates, placeholders, `AGENTS.md` routing, `.arc-specs.json`, ignored brownfield archives, Mermaid fences/labels, and CLI exit codes. It also covers installer destination resolution, safe copy/replace behavior, hook rendering and backups, Git worktree hook paths, dry runs, installed-package execution, and hook execution (skip, pass, fail, and full/UI/deploy/evidence detection). Plugin tests cover the Claude Code and Codex marketplaces, Agent Plugins 1.1.0 portability, Claude Code dependencies, skill frontmatter, the core payload mirror, cloud-edition generation, integration boundaries, author/license attribution, and drift detection via `scripts/build_plugins.py --check`. Plugin tests skip inside an installed skill-only copy because generated plugin catalogs live at the repository root.

To rebuild or verify the generated plugin files:

```bash
python scripts/build_plugins.py
python scripts/build_plugins.py --check
```

## CI

`.github/workflows/ci.yml` runs on pushes and pull requests with read-only `contents` permission:

- the full unittest suite on Ubuntu with Python 3.10 and 3.13, Windows with Python 3.13, and macOS with Python 3.13;
- a `python scripts/build_plugins.py --check` step that fails if generated plugin packages or marketplaces drift from their sources;
- an installer smoke test on Ubuntu, Windows, and macOS that installs into a temporary skills directory and runs the test suite from the installed copy.

CI validates this skill package, not consuming projects. It uses only `actions/checkout` and `actions/setup-python`; no third-party Python dependencies are installed.

## License

MIT (c) 2026 Chethan Kumar Jagadish Ulavi. See [`LICENSE`](LICENSE).

## Design limits

- The validator reads fixed table columns and heading names from `references/templates.md`. If you rename them in generated docs, validation fails by design.
- `TODO` or `TBD` in normal prose is allowed; a stub in a field value or at the start of a line is rejected. Code fences and inline code are skipped.
- `AGENTS.md` is optional, but if present it must stay within the configured line limit (default 100) and have a Source of Truth bullet for each core document.
- Quick writes no documents; if you want traceability for a small change, request Standard.
- `docs/changes/` archives are not validated; they are optional history, not active specs.
- Converge cannot make unrun checks pass. It records what the user reports and leaves the rest unverified.
- The installer, pre-commit hook, and CI workflow are opt-in distribution tooling. Nothing is installed into your projects automatically. The hook validates structure and traceability only, skips repositories without all three core docs, and allows the commit with a warning if Python 3.10+ is unavailable.
- Plugin packages are distribution wrappers around this skill, not new agent behavior. Integration plugins route to optional companion skills only when those companions are already installed; no plugin bundle contains third-party skills, MCP servers, credentials, or automatic hooks.
- Generated plugin files must be rebuilt with `scripts/build_plugins.py` after skill changes; `tests/test_plugins.py` and CI fail when they drift.
- CI tests this repository only; it is not copied into installed skills or added to consuming repositories.
