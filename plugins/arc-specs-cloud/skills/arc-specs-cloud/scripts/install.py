#!/usr/bin/env python3
"""Install Arc Specs into an agent skills directory and optionally add a project git hook.

The installer copies this skill package and can install an optional pre-commit
hook into a project repository. It does not install third-party dependencies,
run tests, or modify project source files.
"""

from __future__ import annotations

import argparse
import os
import shutil
import stat
import sys
import tempfile
from pathlib import Path

SKILL_NAME = "arc-specs"
PACKAGE_ITEMS = (
    "SKILL.md",
    "README.md",
    "LICENSE",
    "references",
    "scripts",
    "tests",
    "evals",
    "hooks",
)
IGNORE_NAMES = {"__pycache__", ".git", ".pytest_cache", ".mypy_cache", ".DS_Store"}
HOOK_MARKER = "managed-by: arc-specs-installer"
HOOK_PLACEHOLDER = "@VALIDATOR@"


class InstallError(RuntimeError):
    """A user-facing installation problem."""


def source_root() -> Path:
    return Path(__file__).resolve().parents[1]


def resolve_dest(
    dest: str | Path | None = None,
    skills_dir: str | Path | None = None,
    agent: str | None = None,
    scope: str = "user",
    home: Path | None = None,
    cwd: Path | None = None,
) -> Path:
    provided = [
        name
        for name, value in (("--dest", dest), ("--skills-dir", skills_dir), ("--agent", agent))
        if value
    ]
    if not provided:
        raise InstallError(
            "Choose a destination: --dest PATH, --skills-dir DIR, or --agent claude [--scope user|project]."
        )
    if len(provided) > 1:
        raise InstallError(f"Use only one destination option; got {', '.join('--' + name for name in provided)}.")
    if agent is None and scope != "user":
        raise InstallError("--scope is only valid with --agent.")

    cwd_dir = Path(cwd) if cwd is not None else Path.cwd()
    home_dir = Path(home) if home is not None else Path.home()

    if dest:
        path = Path(dest).expanduser()
        return path if path.is_absolute() else cwd_dir / path
    if skills_dir:
        base = Path(skills_dir).expanduser()
        base = base if base.is_absolute() else cwd_dir / base
        return base / SKILL_NAME

    if agent != "claude":
        raise InstallError(f"Unknown agent preset: {agent!r}. Use --skills-dir or --dest for other agents.")
    base = home_dir if scope == "user" else cwd_dir
    return base / ".claude" / "skills" / SKILL_NAME


def _looks_like_arc_specs(path: Path) -> bool:
    skill_file = path / "SKILL.md"
    try:
        text = skill_file.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False
    return "name: arc-specs" in text


def _is_dangerous_target(dest: Path) -> bool:
    candidates = {
        Path(dest.anchor).resolve(),
        Path.home().resolve(),
        Path.cwd().resolve(),
        source_root().resolve(),
    }
    return dest.resolve() in candidates


def check_skill_target(dest: Path, force: bool = False) -> None:
    dest = dest.expanduser().resolve()
    if _is_dangerous_target(dest):
        raise InstallError(f"Refusing to install into a dangerous target: {dest}")
    if not dest.exists():
        return
    if not dest.is_dir():
        raise InstallError(f"Destination exists and is not a directory: {dest}")
    if not any(dest.iterdir()):
        return
    if not _looks_like_arc_specs(dest):
        raise InstallError(
            f"Refusing to overwrite a non-empty directory that is not an Arc Specs install: {dest}"
        )
    if not force:
        raise InstallError(f"Arc Specs is already installed at {dest}; rerun with --force to update it.")


def _package_ignore(directory: str, names: list[str]) -> set[str]:
    ignored = set()
    for name in names:
        if name in IGNORE_NAMES or name.endswith((".pyc", ".pyo")):
            ignored.add(name)
    return ignored


def check_source() -> None:
    root = source_root()
    missing = [item for item in PACKAGE_ITEMS if not (root / item).exists()]
    if missing:
        raise InstallError(f"Arc Specs package is incomplete at {root}; missing: {', '.join(missing)}")
    if not (root / "hooks" / "pre-commit").is_file():
        raise InstallError(f"Arc Specs package is missing hooks/pre-commit at {root}")


def install_skill(dest: Path, force: bool = False) -> Path:
    dest = dest.expanduser().resolve()
    check_skill_target(dest, force)
    check_source()
    src = source_root()
    dest.parent.mkdir(parents=True, exist_ok=True)

    staging = Path(tempfile.mkdtemp(prefix=".arc-specs-install-", dir=dest.parent))
    try:
        os.chmod(staging, 0o755)
        for item in PACKAGE_ITEMS:
            source = src / item
            target = staging / item
            if source.is_dir():
                shutil.copytree(source, target, ignore=_package_ignore)
            else:
                shutil.copy2(source, target)

        backup: Path | None = None
        if dest.exists():
            backup = Path(tempfile.mkdtemp(prefix=".arc-specs-backup-", dir=dest.parent))
            backup.rmdir()
            os.replace(dest, backup)
        try:
            os.replace(staging, dest)
        except OSError:
            if backup is not None and backup.exists() and not dest.exists():
                os.replace(backup, dest)
            raise
        else:
            if backup is not None:
                shutil.rmtree(backup, ignore_errors=True)
    finally:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)
    return dest


def resolve_git_hooks_dir(project_root: Path) -> Path:
    root = project_root.expanduser().resolve()
    if not root.is_dir():
        raise InstallError(f"Project root does not exist or is not a directory: {root}")
    dot_git = root / ".git"
    if dot_git.is_dir():
        git_dir = dot_git
    elif dot_git.is_file():
        raw = dot_git.read_text(encoding="utf-8", errors="replace").strip()
        if not raw.lower().startswith("gitdir:"):
            raise InstallError(f"Cannot read gitdir from {dot_git}")
        target = raw.split(":", 1)[1].strip()
        git_dir = Path(target)
        if not git_dir.is_absolute():
            git_dir = root / git_dir
        git_dir = git_dir.resolve()
        if not git_dir.is_dir():
            raise InstallError(f"Git directory from {dot_git} does not exist: {git_dir}")
    else:
        raise InstallError(f"Not a git repository (no .git directory or file): {root}")
    return git_dir / "hooks"


def check_hook_target(project_root: Path, force: bool = False) -> tuple[Path, Path]:
    hooks_dir = resolve_git_hooks_dir(project_root)
    hook_path = hooks_dir / "pre-commit"
    if hook_path.exists():
        if hook_path.is_dir():
            raise InstallError(f"Hook path is a directory, not a file: {hook_path}")
        content = hook_path.read_text(encoding="utf-8", errors="replace")
        if HOOK_MARKER not in content and not force:
            raise InstallError(
                f"{hook_path} already exists and is not managed by Arc Specs; "
                "rerun with --force to back it up and replace it."
            )
    return hooks_dir, hook_path


def _sh_quote(value: str) -> str:
    return "'" + value.replace("'", "'\"'\"'") + "'"


def render_hook(validator_path: Path) -> str:
    template = source_root() / "hooks" / "pre-commit"
    try:
        text = template.read_text(encoding="utf-8")
    except OSError as exc:
        raise InstallError(f"Could not read hook template {template}: {exc}") from exc
    if HOOK_PLACEHOLDER not in text:
        raise InstallError(f"Hook template {template} is missing {HOOK_PLACEHOLDER}")
    normalized = text.replace("\r\n", "\n")
    quoted = _sh_quote(validator_path.expanduser().resolve().as_posix())
    return normalized.replace(HOOK_PLACEHOLDER, quoted)


def _unique_backup(path: Path) -> Path:
    candidate = path.with_name(path.name + ".arc-specs-backup")
    index = 1
    while candidate.exists():
        candidate = path.with_name(f"{path.name}.arc-specs-backup.{index}")
        index += 1
    return candidate


def install_hook(project_root: Path, validator_path: Path, force: bool = False) -> tuple[Path, Path | None]:
    hooks_dir, hook_path = check_hook_target(project_root, force)
    hooks_dir.mkdir(parents=True, exist_ok=True)
    rendered = render_hook(validator_path)

    backup: Path | None = None
    if hook_path.exists():
        current = hook_path.read_text(encoding="utf-8", errors="replace")
        if HOOK_MARKER not in current:
            backup = _unique_backup(hook_path)
            shutil.copy2(hook_path, backup)

    with hook_path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(rendered)
    mode = hook_path.stat().st_mode
    os.chmod(hook_path, mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return hook_path, backup


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="install.py",
        description="Install Arc Specs into an agent skills directory and optionally add a project git hook.",
        epilog=(
            "Examples:\n"
            "  python scripts/install.py --agent claude\n"
            "  python scripts/install.py --agent claude --scope project\n"
            "  python scripts/install.py --skills-dir ~/.config/opencode/skills\n"
            "  python scripts/install.py --dest ./tools/skills/arc-specs --force\n"
            "  python scripts/install.py --agent claude --hook .\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--dest", metavar="PATH", help="Exact destination directory for the installed skill.")
    parser.add_argument(
        "--skills-dir",
        metavar="DIR",
        help="Parent skills directory; installs into DIR/arc-specs.",
    )
    parser.add_argument(
        "--agent",
        choices=("claude",),
        help="Install preset for a supported agent. Use --skills-dir or --dest for other agents.",
    )
    parser.add_argument(
        "--scope",
        choices=("user", "project"),
        default="user",
        help="Install scope for --agent claude: user (~/.claude/skills) or project (./.claude/skills).",
    )
    parser.add_argument(
        "--hook",
        metavar="PROJECT_ROOT",
        help="Also install the optional pre-commit hook into this git repository.",
    )
    parser.add_argument("--force", action="store_true", help="Update an existing Arc Specs install or replace a foreign hook.")
    parser.add_argument("--dry-run", action="store_true", help="Show the planned destinations without writing anything.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        dest = resolve_dest(
            dest=args.dest,
            skills_dir=args.skills_dir,
            agent=args.agent,
            scope=args.scope,
        )
        dest = dest.resolve()
        check_skill_target(dest, args.force)
        check_source()

        project_root: Path | None = None
        hook_path: Path | None = None
        if args.hook:
            project_root = Path(args.hook).expanduser()
            if not project_root.is_absolute():
                project_root = Path.cwd() / project_root
            project_root = project_root.resolve()
            _, hook_path = check_hook_target(project_root, args.force)

        if args.dry_run:
            print(f"Dry run: would install Arc Specs to {dest}")
            if hook_path is not None:
                print(f"Dry run: would install pre-commit hook at {hook_path}")
            return 0

        install_skill(dest, args.force)
        validator_path = dest / "scripts" / "verify_specs.py"
        print(f"Installed Arc Specs to {dest}")
        print(f"Validator: {validator_path}")

        if project_root is not None:
            installed_hook, backup = install_hook(project_root, validator_path, args.force)
            print(f"Installed pre-commit hook at {installed_hook}")
            if backup is not None:
                print(f"Backed up existing hook to {backup}")

        print("Next: start a new agent session and ask it to use arc-specs, or run the validator command above.")
        return 0
    except InstallError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"ERROR: file operation failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
