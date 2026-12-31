<p align="center">
  <img src="assets/readme-banner.svg" alt="Arc Specs: Spec it right. Prove every change." width="100%" />
</p>

<p align="center">
  <strong>Spec it right. Prove every change.</strong><br>
  A free, MIT-licensed Agent Skill for right-sized planning with a decision ledger,
  explicit assumptions, deterministic traceability and evidence over claims.
</p>

<p align="center">
  <a href="https://chethankumar443.github.io/Arc-Specs/"><img alt="Live website" src="https://img.shields.io/badge/Website-Arc%20Specs-123b2c?style=flat-square"></a>
  <a href="https://github.com/Chethankumar443/Arc-Specs/releases"><img alt="Version" src="https://img.shields.io/badge/Version-2.3.0-1d5942?style=flat-square"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-123b2c?style=flat-square"></a>
  <img alt="Runtime: Plain Markdown" src="https://img.shields.io/badge/Runtime-Plain%20Markdown-1a1917?style=flat-square">
  <img alt="API Keys: None" src="https://img.shields.io/badge/API%20Keys-None-1a1917?style=flat-square">
</p>

**Author:** [Chethan Kumar Jagadish Ulavi](https://github.com/Chethankumar443)

Arc Specs is a portable agent skill. Small projects and small changes stay in chat with no documents. Larger ideas become the smallest useful set of planning documents, with locked decisions, explicit assumptions, traceable requirements and a deterministic validator. After the build, a later Converge mode checks delivered work against the spec using only user-reported evidence.

The agent never runs your install, build, test, lint, migration, deploy or server commands. You stay in charge of your environment.

- **Website:** https://chethankumar443.github.io/Arc-Specs/
- **Repository:** https://github.com/Chethankumar443/Arc-Specs
- **Version:** 2.3.0

## Contents

- [When to use it](#when-to-use-it)
- [Quick start](#quick-start)
- [Profiles](#profiles)
- [Modes](#modes)
- [The planning flow](#the-planning-flow)
- [Decision ledger and traceability](#decision-ledger-and-traceability)
- [Command policy](#command-policy)
- [Install](#install)
- [Plugins](#plugins)
- [Optional pre-commit hook](#optional-pre-commit-hook)
- [Validator](#validator)
- [Optional project config](#optional-project-config)
- [Brownfield projects](#brownfield-projects)
- [Evals](#evals)
- [Repository layout](#repository-layout)
- [Development and website](#development-and-website)
- [Run the tests](#run-the-tests)
- [CI](#ci)
- [FAQ](#faq)
- [Design limits](#design-limits)
- [License](#license)

## When to use it

Use Arc Specs when you want to:

- handle a small project or small change quickly, with no documentation overhead;
- turn a rough project or feature idea into a spec, architecture review and build plan;
- be grilled when genuine doubts need clarification;
- assess feasibility or make a go/no-go decision before committing;
- check built work against the spec without fake "verified" claims;
- run a repository audit or diff/PR review;
- keep decisions, assumptions, requirements, tasks and tests traceable across sessions.

Do not use it for ordinary coding, debugging or general code review.

## Quick start

1. Clone the repository:

   ```bash
   git clone https://github.com/Chethankumar443/Arc-Specs.git
   ```

2. Install the skill for your agent (or see [Install](#install) for every route):

   ```bash
   python scripts/install.py --agent claude
   ```

   Use `py -3` on Windows or `python3` on macOS/Linux when `python` is unavailable.

3. Open your project in your agent and ask for a plan:

   > Plan user invitations with a decision ledger and traceable requirements.

   For a small change, ask for the Quick path instead:

   > Fix the CSV export bug; keep it quick.

4. Run the validator yourself with the command the agent gives you. Exit `0` means the documents are structurally traceable.

[Install the Claude Code plugin](#plugins) instead if you prefer managed installs and updates.

## Profiles

| Profile | When | Required artifacts |
| :--- | :--- | :--- |
| **Quick** | Default for small projects, bug fixes and small changes: one small app/script/CLI or a few related files; no high-risk triggers; acceptance checks fit in a few lines; reversible | None. Chat-only refined scope, assumptions and acceptance checks |
| **Standard** | Docs, a spec or traceability requested; one team spans multiple sessions or agents; multiple components; or a shared contract/data model changes | `docs/SPEC.md`, `docs/PLAN.md`, `docs/DECISIONS.md`; optional `AGENTS.md` |
| **Full** | Money, permissions, privacy, safety, regulated data; multi-consumer migration; multiple teams or parallel agents; or a long-lived production system where deployment and rollback matter | Standard plus `docs/TESTING.md`; `docs/NAVIGATION.md` for UI; `docs/DEPLOYMENT.md` for deployment; `Phase Gates` in `PLAN.md` |

Start with **Quick**. Move to **Standard** only when a Standard trigger applies or documentation is requested. **Full** requires a Full trigger; saying "just do it quick" does not silence a real high-risk trigger — the agent explains the risk and lets you decide.

## Modes

| Mode | Writes | Purpose |
| :--- | :--- | :--- |
| **Quick** | Nothing | Chat-only scope, acceptance checks or smallest complete change for small work |
| **Plan** | Profile artifacts | Standard/Full spec, architecture review, plan, decisions and user-run validation |
| **Grill** | Nothing | Opt-in exhaustive clarification interview in numbered batches |
| **Assess** | Nothing | Read-only, timeboxed feasibility or go/no-go assessment |
| **Converge** | `docs/EVIDENCE.md`, statuses, log row | Tie delivered code/tests to FR/NFR using user-reported results |
| **Audit** | Nothing by default | Repository audit, using `ponytail-audit` when installed |
| **Review** | Nothing by default | Diff/PR review, using `ponytail-review` when installed |

### Grill

Grill is doubt-driven, not automatic. On a normal task the agent asks only genuine blocking questions in one batch: up to 3 for Quick and up to 5 for Standard/Full. Full exhaustive Grill is opt-in: say **"grill me"** or **"grill this idea"**.

The full interview reads the repository first, asks every material doubt in numbered batches of up to 8 questions, gives each question why it matters, 2–3 options, a recommended default and "You decide" or "Defer", and never fills an unanswered gap silently. Unanswered items become explicit assumptions with a default and rationale, or deferred items with a revisit trigger. It ends with `Confirmed`, `Assumptions (delegated)`, `Deferred`, `Still blocking` and a recommendation. It writes no files and starts no implementation until you agree.

### Assess

Triggered by an explicit assess, feasibility, research-spike or go/no-go request. It reads the repository and at most a few authoritative sources, compares 2–4 options including "do nothing / reuse" when viable, separates evidence from assumptions, and ends with **Go**, **Clarify** or **No-go**, the recommendation, risks and the next path. It writes no docs and runs no commands.

### Converge

After implementation, Converge compares code and tests against the locked FR/NFR chain:

- reads source, tests, diffs and docs; never edits code, tests or requirements;
- records `docs/EVIDENCE.md` only from user-reported command output — no invented passes;
- reports code observations (`Observed`, `Partial`, `Missing`) separately from test results (`Pass`, `Fail`, `Unverified`);
- updates task status and Full phase gates only when evidence supports it;
- reports requirement drift, appends a change-log row and asks you to run the validator with `--evidence`.

A task is `Done` only when every linked FR/NFR has passing user-reported evidence. A Full gate is `Pass` only when it cites `Pass` evidence rows.

## The planning flow

For Standard and Full:

1. **Frame** — read-only recon, conditional research and at most one batch of genuine blocking questions. Material assumptions go into the assumptions table. Apply `references/architecture-review.md` and keep alternatives, risks and tradeoffs for `PLAN.md`.
2. **Architecture review** — record the chosen design, strongest rejected alternatives and material risks. Optional contracts belong in `Contracts and Data Model`.
3. **Plan** — write only the selected profile's artifacts using `references/templates.md`, including assumptions, alternatives/risks, task status/dependencies and optional contracts.
4. **Verify** — the agent gives you the validator command and waits for the result. It fixes reported issues and asks you to rerun until exit code `0`.
5. **Hand off** — the coding workflow gets a compact read/start/verify/do-not block. The start point is the first task with `Status` = `Not started` whose dependencies are all `Done`.
6. **Converge (later, optional)** — after the build, record user-reported evidence, update statuses/gates when supported and report drift.

There is no per-message logging, no `MEMORY.md`, no `PHASES.md`, no `IMPLEMENTATION.md` and no `SKILLS_MANIFEST.md`. `docs/DECISIONS.md` records decisions, assumptions, scope or contract changes, gates and verdicts only. Full phase gates live in `docs/PLAN.md`.

## Decision ledger and traceability

- **Decision ledger:** `docs/DECISIONS.md` records the raw request, locked `DEC-xx` decisions, explicit `AS-xx` assumptions, scope or contract changes, gates, verdicts and a change log. Decisions link symmetrically to `FR`/`NFR` requirements. Reversals add a new row with `Supersedes DEC-xx` instead of rewriting history.
- **Explicit assumptions:** every material unknown is an `AS-xx` row with kind, resolution or revisit trigger. Nothing material is guessed silently.
- **Requirements and tasks:** every `FR` and `NFR` is covered by at least one task and one test mapping row. Tasks carry status, dependencies and cycle checks; handoff starts at the first runnable task.
- **Evidence over claims:** `docs/EVIDENCE.md` is created only from user-reported command output. Code observations stay separate from test results, and tasks or gates move only when evidence supports it.

## Command policy

- The agent **never runs** install, build, test, lint, migration, deploy or server commands. It prints the exact commands, why they matter and the expected result for you to run.
- Only read-only Git commands are allowed by default: `git status`, `git diff`, `git log`, `git show`, `git branch --show-current`. Mutating or destructive Git commands require explicit instruction.
- The bundled `verify_specs.py` is run by the user unless they explicitly allow the agent to run it. The optional pre-commit hook runs it automatically on commit when installed.
- Checks that you have not run are reported as **unverified** until you report the output.

## Install

Arc Specs works with any host that follows the open Agent Skills format, including Claude Code, Codex, Cursor, OpenCode and Antigravity. Use one install route per agent.

### Option A: Python installer

Requires Python 3.10+ and uses only the standard library. Run from your Arc Specs checkout.

```bash
# User scope for Claude Code (~/.claude/skills/arc-specs)
python scripts/install.py --agent claude

# Project scope for Claude Code (./.claude/skills/arc-specs)
python scripts/install.py --agent claude --scope project

# Any agent with a skills directory (installs to DIR/arc-specs)
python scripts/install.py --skills-dir ~/.config/opencode/skills

# Exact destination, or update an existing install
python scripts/install.py --dest ./tools/skills/arc-specs --force

# Optional pre-commit hook in a Git repository
python scripts/install.py --agent claude --hook .

# Preview without writing anything
python scripts/install.py --agent claude --hook . --dry-run
```

- Use `py -3` on Windows or `python3` elsewhere when `python` is unavailable.
- Choose exactly one of `--agent`, `--skills-dir` or `--dest`. `--scope` is valid only with `--agent`.
- The installer stages a copy and swaps it into place. It refuses filesystem roots, your home directory, the current directory, the source package and any non-empty directory that is not an existing Arc Specs install.
- Updating requires `--force`; files removed upstream are removed from the install. `--dry-run` writes nothing.
- The installer copies the skill package only and never modifies project docs or installs third-party dependencies.

### Option B: Claude Code plugin

```bash
claude plugin marketplace add Chethankumar443/Arc-Specs
claude plugin install arc-specs@arc-specs
```

Inside a Claude Code session the same actions are `/plugin marketplace add Chethankumar443/Arc-Specs` and `/plugin install arc-specs@arc-specs`. Plugin skills are namespaced by plugin name, so invoke this one as `/arc-specs:arc-specs`; describing the task in plain language also loads it.

Check with `claude plugin list`, update with `claude plugin update arc-specs@arc-specs`, and uninstall with `claude plugin uninstall arc-specs@arc-specs`. One-step install in Claude Code v2.1.292 or later is `claude plugin install arc-specs --marketplace Chethankumar443/Arc-Specs`.

Codex can add the same catalog with `codex plugin marketplace add Chethankumar443/Arc-Specs`, then install plugins from its Plugins Directory.

### Option C: manual copy

Clone the repository, then copy the package root (`SKILL.md`, `README.md`, `LICENSE`, `references/`, `scripts/`, `tests/`, `evals/` and `hooks/`) into your agent's skills directory.

| Agent | Project folder | Global folder |
| :--- | :--- | :--- |
| Antigravity (IDE, App, CLI) | `.agents/skills/arc-specs/` | `~/.gemini/config/skills/arc-specs/` or `~/.agents/skills/arc-specs/` |
| OpenCode | `.opencode/skills/arc-specs/` (also reads `.agents/skills/`) | `~/.config/opencode/skills/arc-specs/` or `~/.agents/skills/arc-specs/` |
| Claude Code | `.claude/skills/arc-specs/` | `~/.claude/skills/arc-specs/` |
| Codex, Cursor and other Agent Skills hosts | `.agents/skills/arc-specs/` | `~/.agents/skills/arc-specs/` |

A single copy in `.agents/skills/arc-specs/` works for Antigravity, OpenCode, Codex, Cursor and most Agent Skills hosts. Confirm `SKILL.md` is at the root of the installed folder and its frontmatter name is `arc-specs`. Update by replacing the folder; remove by deleting it.

### Update and remove

- **Installer:** rerun with the same destination flag plus `--force`. Delete the installed folder to remove it.
- **Plugin:** `claude plugin update arc-specs@arc-specs`, then `/reload-plugins` if Claude Code asks. Uninstall with `claude plugin uninstall arc-specs@arc-specs`; refresh the catalog with `claude plugin marketplace update arc-specs`.
- **Manual copy:** `git pull` in your checkout, copy over the old folder, or delete the folder to remove.
- Updating or reinstalling never touches `docs/SPEC.md`, `docs/PLAN.md`, `docs/DECISIONS.md` or `docs/EVIDENCE.md` in your project.

## Plugins

This repository is also a plugin marketplace. It ships five portable Agent Plugins 1.1.0 packages under `plugins/`, each with a Claude Code manifest at `.claude-plugin/plugin.json`:

| Plugin | Role | What it adds | Requires |
| :--- | :--- | :--- | :--- |
| `arc-specs` | Required (core) | Complete Arc Specs skill: references, validator, installer, hook template, tests and evals | Nothing |
| `arc-specs-cloud` | Cloud | Cloud/remote-session edition with explicit Cloud Session Rules and no assumptions about local installs, hooks or user configuration | `arc-specs` |
| `arc-specs-ponytail` | Integration | Routing for build handoff, audits and reviews to installed Ponytail companions, with inline fallbacks | `arc-specs` |
| `arc-specs-find-skills` | Integration | One post-stack-lock `find-skills` lookup showing up to 3 skills in chat; you decide whether to install anything | `arc-specs` |
| `arc-specs-prompt-translator` | Integration | Uses the installed `prompt-translator` skill for Raw-to-Pro translation while Arc Specs assumptions, traceability and command policy stay authoritative | `arc-specs` |

```bash
claude plugin marketplace add Chethankumar443/Arc-Specs
claude plugin install arc-specs@arc-specs
# Optional add-ons
claude plugin install arc-specs-cloud@arc-specs
claude plugin install arc-specs-ponytail@arc-specs
claude plugin install arc-specs-find-skills@arc-specs
claude plugin install arc-specs-prompt-translator@arc-specs
```

Plugin boundaries:

- No plugin package contains an MCP server, remote endpoint, credential request or automatic hook.
- Plugins never install hooks, skills or dependencies automatically. The pre-commit hook remains an opt-in installer action.
- Integration plugins bundle routing only; when a companion is absent, Arc Specs uses its inline fallback instead of blocking.
- `arc-specs-cloud` and integration plugins declare `arc-specs` as a Claude Code dependency. Agent Plugins clients without dependency resolution should install `plugins/arc-specs` first or alongside them.
- `plugins/`, `.claude-plugin/marketplace.json` and `.agents/plugins/marketplace.json` are generated by `scripts/build_plugins.py`. Run `python scripts/build_plugins.py` after changing the skill and `python scripts/build_plugins.py --check` to verify they are in sync.
- Plugin packages are generated from the same payload list as the installer. Optional companions (`find-skills`, `ponytail*`, `prompt-translator`) are never installed automatically; the agent delegates only when they are already installed.

## Optional pre-commit hook

`hooks/pre-commit` is optional and runs the validator before commit when the three core docs exist.

```bash
python scripts/install.py --agent claude --hook /path/to/project
```

- Runs only when `docs/DECISIONS.md`, `docs/SPEC.md` and `docs/PLAN.md` all exist; otherwise exits `0`.
- Infers `standard` or `full` from `docs/TESTING.md` and adds `--ui`, `--deploy` and `--evidence` when those docs exist.
- Uses `ARC_SPECS_VALIDATOR` when set, otherwise the embedded validator path, falling back to `<project>/scripts/verify_specs.py`.
- Tries `python3`, `python` and `py -3`, requiring Python 3.10+. If none is available it warns and allows the commit.
- Leaves a foreign `pre-commit` hook untouched unless `--force` is passed; with `--force` the old hook is backed up as `pre-commit.arc-specs-backup` (or a numbered name).
- Bypass with `git commit --no-verify` for an intentional work-in-progress docs state.

See [`hooks/README.md`](hooks/README.md) for manual install and environment-variable details.

## Validator

Requires Python 3.10+ and uses only the standard library. Run it yourself unless you explicitly allow the agent to run local read-only checks.

```bash
python scripts/verify_specs.py --root <project-root> --profile standard
python scripts/verify_specs.py --root <project-root> --profile standard --evidence
python scripts/verify_specs.py --root <project-root> --profile full --ui --deploy
python scripts/verify_specs.py --root <project-root> --profile full --ui --deploy --evidence
```

Use only applicable flags. Exit codes: `0` means validation passed; `1` means validation issues were found and each prints a rule ID, file, line, problem and suggested action; `2` means invalid usage or project root.

### What it verifies

- Required files for the selected profile, optional flags and configured `extra_docs`.
- Exact level-2 heading order and uniqueness in each generated document.
- Required prose sections are not empty (for example Problem, Goals, Success Measures, Approach, Rollout).
- Assumptions table (`AS-xx`, kind, resolution/revisit trigger) in `DECISIONS.md`.
- Locked decision IDs and symmetric `DEC <-> FR/NFR` links.
- Functional and non-functional requirement IDs, duplicates, and dangling or wrong-type references.
- `Alternatives and Risks` table in `PLAN.md`, plus optional `Contracts and Data Model` table whenever that heading is present.
- `Tasks`: valid statuses (`Not started`, `In progress`, `Blocked`, `Done`), dependencies (`T-xx` or `none - <reason>`), unknown/self/cycle dependencies, and dependency status consistency.
- Every FR/NFR is covered by at least one task and one test mapping row.
- `EVIDENCE.md` (when present or `--evidence`): IDs, requirement/task links, task-requirement match, result enum, timestamp and unknown references.
- Change Log: entries, timestamps and real `DEC-xx` references (no unresolved or unknown DEC IDs).
- Full profile: `Phase Gates` section, exactly four rows, status enum, and `Pass`/`Fail` evidence binding to existing `EV-xx` rows with matching results.
- Placeholders in prose and table values (such as `TBD`, `TODO` stubs, `<Project Name>`, `[FILL IN ...]`, `DEC-xx`, `YYYY-MM-DD`). Fenced code blocks and inline code are skipped, and the raw prompt in `DECISIONS.md` section 1 is excluded.
- `AGENTS.md` line budget and bullet routing to `SPEC.md`, `PLAN.md` and `DECISIONS.md` under `Source of Truth`.
- `.arc-specs.json`: allowed keys, types, paths, duplicates and reserved-path collisions.
- Unclosed code fences and unquoted Mermaid node labels containing parentheses or colons.

### What it does not verify

- whether the architecture, requirements or decisions are correct;
- whether requirements are complete or the alternatives are genuinely the best ones;
- whether referenced test files exist or pass;
- whether deployment steps actually work;
- full Mermaid rendering (use `mmdc` separately if needed).

Exit code `0` means the documents are structurally traceable, not that the plan is good or the build is done. Converge mode and user-reported evidence cover the delivery gap.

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
- `extra_docs`: project or organisation documents required for the listed profiles (`standard` and/or `full`). Each `path` must stay inside the project root, be unique and not collide with a built-in Arc Specs document. Optional `headings` must appear as level-2 sections in order; placeholders are scanned. An organisation preset is simply a committed `.arc-specs.json` plus its extra document templates in the repository template.
- Unknown keys, duplicate paths, invalid JSON, path traversal and drive-qualified paths fail with `CONFIG-INVALID`.

## Brownfield projects

Arc Specs uses living specs plus optional plan archives, not per-change delta folders. For an existing repository:

1. Archive a completed or superseded plan to `docs/changes/<YYYY-MM-DD>-<slug>/PLAN.md` with a short `SUMMARY.md` when you want history. The validator ignores `docs/changes/`.
2. Update the affected sections of active `docs/SPEC.md`, keeping unaffected IDs stable.
3. Replace active `docs/PLAN.md` with the new change plan, including affected contracts and coupled regression suites.
4. Append decisions to `docs/DECISIONS.md`; mark reversals with `Supersedes DEC-xx` instead of editing old rows.
5. Keep `docs/EVIDENCE.md` append-only.

## Evals

`evals/` contains a behavioral eval suite for the skill, separate from validator unit tests:

- `evals/scenarios.md` — 14 fixed scenarios (Quick, Standard, Full, brownfield, handoff, Grill, Assess, Converge, safety, fallback);
- `evals/rubric.md` — six scored dimensions (`0–2` each), hard fails, comparison protocol and report template.

This is a manual or harness-driven protocol, not an automated benchmark. No eval results are claimed yet.

## Repository layout

```text
arc-specs/
├── SKILL.md                          # Router, profiles, quick path, mode contracts, command policy
├── README.md
├── LICENSE                           # MIT
├── .agents/plugins/marketplace.json  # Generated Codex plugin catalog
├── .claude-plugin/marketplace.json   # Generated Claude Code plugin catalog
├── .github/workflows/ci.yml          # Unit tests matrix + plugin check + installer smoke test
├── plugins/                          # Generated installable plugin packages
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
│   └── test_plugins.py               # Plugin manifest, payload and marketplace suite
├── evals/
│   ├── README.md                     # How the behavioral evals work
│   ├── scenarios.md                  # Fixed scenario prompts and expectations
│   └── rubric.md                     # Scoring, hard fails, comparison protocol
├── assets/                           # README banner and logo SVGs
├── site/                             # Astro source for the website
└── docs/                             # Built static website served by GitHub Pages
```

The installer does not copy `.github/`, `.claude-plugin/`, `.agents/` or `plugins/` into the installed skill package. CI and marketplace catalogs stay in this repository. Plugin packages embed a copy of the skill payload built from the same source list.

## Development and website

The website in `site/` is an Astro 7 static site with a standalone CSS design system, self-hosted Plus Jakarta Sans and DM Mono fonts via `@fontsource`, and a GSAP 3 motion layer (ScrollTrigger, SplitText, Flip and DrawSVGPlugin) with reduced-motion and no-JavaScript fallbacks. There is no React or Tailwind runtime. The Arc Specs mark and favicon are generated from a Grid Shaper glyph at https://shaper.ui8.dev/. It builds to `docs/` and is served by GitHub Pages at https://chethankumar443.github.io/Arc-Specs/.

Node.js is only needed to build the website, not to use the skill.

```powershell
cd site
npm install
npm run assets
npm run build
```

- `npm run assets` regenerates `site/public/` icons, OG image and manifest, plus `assets/readme-banner.svg` and `assets/readme-logo.svg`.
- `npm run build` writes the static site to `docs/`.
- `npm run dev` serves a local preview.

GitHub Pages is configured to deploy from the `main` branch `/docs` folder. Commit the rebuilt `docs/` folder when site content changes; the `.nojekyll` file keeps `_astro/` assets working.

## Run the tests

From the repository root:

```bash
python -m unittest discover -s tests -v
python scripts/build_plugins.py --check
```

Use `py -3` on Windows or `python3` elsewhere when `python` is unavailable. The suite covers valid Standard and Full projects, task status/dependencies, assumptions, prose content, alternatives/risks, optional contracts, testing/navigation tables, evidence and phase gates, placeholders, `AGENTS.md` routing, `.arc-specs.json`, ignored brownfield archives, Mermaid fences/labels, CLI exit codes, installer destination resolution, safe copy/replace behavior, hook rendering and backups, Git worktree hook paths, dry runs, installed-package execution, hook execution, plugin marketplaces, Agent Plugins 1.1.0 portability, cloud-edition generation, integration boundaries and drift detection.

## CI

`.github/workflows/ci.yml` runs on pushes and pull requests with read-only `contents` permission:

- the full unittest suite on Ubuntu with Python 3.10 and 3.13, Windows with Python 3.13, and macOS with Python 3.13;
- a `python scripts/build_plugins.py --check` step that fails if generated plugin packages or marketplaces drift from their sources;
- an installer smoke test on Ubuntu, Windows and macOS that installs into a temporary skills directory and runs the test suite from the installed copy.

CI validates this skill package, not consuming projects. It uses only `actions/checkout` and `actions/setup-python`; no third-party Python dependencies are installed.

## FAQ

### Is Arc Specs free?

Yes. It is free and open source under the MIT license. There is no paid tier, no account and no API key. Your agent's own model and web-search usage is billed by whoever provides your agent.

### What makes it different from a spec template?

A template only gives you headings. Arc Specs routes the request, chooses a right-sized profile, challenges assumptions, records decisions, checks deterministic traceability and hands off to a coding workflow. Small changes stay chat-only with no documents at all.

### Which AI agents does it work with?

Any host that follows the open Agent Skills format, including Claude Code, Codex, Cursor, OpenCode and Antigravity. It is plain Markdown with no runtime dependency. Optional plugin packages cover Claude Code and Codex, including a cloud-session edition and opt-in integrations.

### Does it need API keys, Node.js or third-party Python packages?

No. The skill needs only an agent that can read and write files and fetch web pages. The optional validator, installer and plugin builder require Python 3.10+ and use only the standard library. Node.js is only for building this website.

### Does it run my build, tests or install commands?

No. The command policy keeps you in charge: the agent never runs install, build, test, lint, migration, deploy or server commands, and only read-only Git commands are allowed by default. It prints the exact commands and expected result for you to run. Anything you have not run is reported as unverified.

### What is the decision ledger?

`docs/DECISIONS.md` records the raw request, locked `DEC-xx` decisions, explicit `AS-xx` assumptions, scope or contract changes, gates, verdicts and a change log. Decisions link to FR/NFR requirements in both directions. Reversals add a new row with `Supersedes` rather than editing old history.

### When do I get documents instead of a chat-only answer?

Quick is the default for small projects, bug fixes and small changes and writes nothing. Standard applies when docs or traceability are requested, multiple sessions or components are involved, or a shared contract changes. Full applies to money, permissions, privacy, safety, regulated data, multi-consumer migrations, multiple teams or long-lived production systems. A high-risk trigger is not silenced by asking for quick.

### What does Converge mode do?

After implementation, Converge compares code and tests against the locked spec. It never edits code, tests or requirements. It records `docs/EVIDENCE.md` only from user-reported command output, separates code observations (`Observed`, `Partial`, `Missing`) from test results (`Pass`, `Fail`, `Unverified`), updates tasks and Full phase gates only when evidence supports them, and reports requirement drift.

### What does verify_specs.py check, and what does it not check?

It checks required files, exact heading order, non-empty prose, assumptions, symmetric DEC and FR/NFR links, alternatives and risks, optional contracts, task statuses and dependencies, test coverage, evidence rows, change logs, phase gates, placeholders, `AGENTS.md` routing, `.arc-specs.json` and Mermaid fences. It does not judge whether the architecture is right, requirements are complete, referenced tests exist or pass, or deployment works. Exit 0 means structurally traceable, not that the plan is good or the build is done.

### The skill is installed, but my agent doesn't seem to use it. What now?

Start a new session in the project where you installed it and describe the task in plain language. In Claude Code, check that the skill appears in the slash menu or run `/reload-plugins` after installing the plugin. For a manual copy, confirm the folder contains `SKILL.md` at its root. Standalone installs use `/arc-specs`; plugin installs use `/arc-specs:arc-specs`.

### I installed it twice: as a skill and as the Claude Code plugin. Is that a problem?

They load under different names, so nothing breaks, but you only need one. Keep whichever update path you prefer and remove the other.

### Will updating or reinstalling erase my project documents?

No. `docs/SPEC.md`, `docs/PLAN.md`, `docs/DECISIONS.md` and `docs/EVIDENCE.md` live in your project. The installer replaces only the installed skill files. Back up project documents like any other repository files; they are plain Markdown.

### Can I use it on an existing repository or for client projects?

Yes. Arc Specs keeps living specs, updates affected sections while keeping unaffected IDs stable, archives superseded plans under `docs/changes/` when you want history and appends to evidence. Run it in each project or client folder. The MIT license lets you use, modify and share it while keeping the copyright notice.

### python, python3 or py is not found.

The installer and validator need Python 3.10 or newer. On Windows try `py -3`; on macOS and Linux try `python3`. If you cannot install Python, use the manual copy route: the skill itself is plain Markdown, though you will not be able to run the optional validator or installer.

## Design limits

- It is a skill: instructions the agent follows, not enforced software.
- The validator proves structural traceability, not that the architecture is right, the requirements are complete or the build works.
- The validator reads fixed table columns and heading names from `references/templates.md`. Renaming them in generated docs fails validation by design.
- `TODO` or `TBD` in normal prose is allowed; a stub in a field value or at the start of a line is rejected. Code fences and inline code are skipped.
- `AGENTS.md` is optional, but if present it must stay within the configured line limit (default 100) and have a Source of Truth bullet for each core document.
- Quick writes no documents. Ask for Standard when you want a decision ledger and traceability.
- `docs/changes/` archives are not validated; they are optional history, not active specs.
- The agent never runs install, build, test, lint, migration, deploy or server commands. You run them and report the output. Converge cannot make unrun checks pass; anything you did not report stays unverified.
- The installer, pre-commit hook and CI workflow are opt-in distribution tooling. Nothing is installed into your projects automatically. The hook validates structure and traceability only, skips repositories without all three core docs, and allows the commit with a warning if Python 3.10+ is unavailable.
- Optional plugins route to companion skills only when those companions are already installed. Nothing is installed automatically; no plugin bundle contains third-party skills, MCP servers, credentials or automatic hooks.
- Generated plugin files must be rebuilt with `scripts/build_plugins.py` after skill changes; `tests/test_plugins.py` and CI fail when they drift.
- CI tests this repository only; it is not copied into installed skills or added to consuming repositories.

## License

MIT © 2026 Chethan Kumar Jagadish Ulavi. See [`LICENSE`](LICENSE).
