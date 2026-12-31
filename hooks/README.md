# Arc Specs Git Hook

`hooks/pre-commit` is an optional Git pre-commit hook for projects that keep Arc Specs docs. It validates the docs before commit so broken traceability is caught locally.

## Behavior

- Runs only when `docs/DECISIONS.md`, `docs/SPEC.md`, and `docs/PLAN.md` all exist. Repositories with no Arc Specs docs, or with a partial draft, are skipped.
- Detects the profile from the docs: `docs/TESTING.md` selects `full`; otherwise `standard`. It adds `--ui`, `--deploy`, and `--evidence` when those documents exist.
- Uses `ARC_SPECS_VALIDATOR` when set, otherwise the validator path embedded by `scripts/install.py`. If that file is missing, it falls back to `scripts/verify_specs.py` in the project. If none is found, it fails with a clear message.
- Uses `python3`, then `python`, then `py -3`, requiring Python 3.10 or newer. If no suitable Python is found, it warns and lets the commit proceed.
- Never installs anything and never runs application build, test, lint, migration, deploy, or server commands.

If the hook is blocking an intentional in-progress docs commit, bypass it with `git commit --no-verify`.

## Install

Recommended: let the installer copy the hook and bake in the validator path.

```bash
# Install the skill for Claude Code (user scope) and add the hook to this git repo
python scripts/install.py --agent claude --hook .

# Install to a custom location and add the hook to another repo
python scripts/install.py --dest ~/tools/skills/arc-specs --hook C:/work/my-project
```

- The hook is written to the repository's Git hooks directory (`pre-commit`, or the worktree's shared hooks directory).
- An existing hook not managed by Arc Specs is left alone unless you pass `--force`; with `--force`, the old hook is backed up as `pre-commit.arc-specs-backup` (or a numbered name) before replacement.
- Re-running the installer updates a hook it already manages without `--force`.
- Use `--dry-run` to see what would happen without writing anything.

Manual install: copy `hooks/pre-commit` to `.git/hooks/pre-commit`, make it executable, and either set `ARC_SPECS_VALIDATOR` or place `verify_specs.py` at `<project>/scripts/verify_specs.py`.

```bash
cp hooks/pre-commit .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
export ARC_SPECS_VALIDATOR="$HOME/.claude/skills/arc-specs/scripts/verify_specs.py"
```

This hook is a convenience gate, not a replacement for CI or review. The validator checks structure and traceability only; it does not prove the architecture is correct or that tests pass. See `references/workflow.md` for the validator's exact limits.
