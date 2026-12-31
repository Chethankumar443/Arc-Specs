"""Tests for the Arc Specs installer and pre-commit hook (stdlib only)."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
SCRIPTS_DIR = TESTS_DIR.parent / "scripts"
for _path in (str(TESTS_DIR), str(SCRIPTS_DIR)):
    if _path not in sys.path:
        sys.path.insert(0, _path)
import install as installer  # noqa: E402
from test_verify_specs import full_files, valid_files  # noqa: E402


def find_posix_shell() -> str | None:
    """Return a shell that can run the sh hook, or None when unavailable."""
    if os.name != "nt":
        return shutil.which("sh")
    candidates = [
        r"C:\Program Files\Git\bin\bash.exe",
        r"C:\Program Files\Git\usr\bin\sh.exe",
        r"C:\Program Files (x86)\Git\bin\bash.exe",
    ]
    for candidate in candidates:
        if Path(candidate).is_file():
            return candidate
    bash = shutil.which("bash")
    if bash and "windowsapps" not in bash.lower():
        return bash
    return None


SHELL = find_posix_shell()
GIT = shutil.which("git")


class InstallerTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.home = self.root / "home"
        self.cwd = self.root / "cwd"
        self.home.mkdir()
        self.cwd.mkdir()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def make_project(self, name: str = "project") -> Path:
        project = self.root / name
        (project / ".git" / "hooks").mkdir(parents=True)
        return project

    def test_resolve_dest_user_claude(self) -> None:
        dest = installer.resolve_dest(agent="claude", home=self.home, cwd=self.cwd)
        self.assertEqual(dest, self.home / ".claude" / "skills" / "arc-specs")

    def test_resolve_dest_project_claude(self) -> None:
        dest = installer.resolve_dest(agent="claude", scope="project", home=self.home, cwd=self.cwd)
        self.assertEqual(dest, self.cwd / ".claude" / "skills" / "arc-specs")

    def test_resolve_dest_skills_dir_relative(self) -> None:
        dest = installer.resolve_dest(skills_dir="tools/skills", home=self.home, cwd=self.cwd)
        self.assertEqual(dest, self.cwd / "tools" / "skills" / "arc-specs")

    def test_resolve_dest_explicit(self) -> None:
        dest = installer.resolve_dest(dest="custom/place", home=self.home, cwd=self.cwd)
        self.assertEqual(dest, self.cwd / "custom" / "place")

    def test_resolve_dest_requires_one_choice(self) -> None:
        with self.assertRaises(installer.InstallError):
            installer.resolve_dest(home=self.home, cwd=self.cwd)
        with self.assertRaises(installer.InstallError):
            installer.resolve_dest(dest="a", agent="claude", home=self.home, cwd=self.cwd)
        with self.assertRaises(installer.InstallError):
            installer.resolve_dest(scope="project", home=self.home, cwd=self.cwd)

    def test_package_ignore_skips_caches(self) -> None:
        ignored = installer._package_ignore("x", ["__pycache__", "a.pyc", "b.pyo", "test_ok.py", "SKILL.md"])
        self.assertEqual(ignored, {"__pycache__", "a.pyc", "b.pyo"})

    def test_install_copies_package(self) -> None:
        dest = self.root / "skills" / "arc-specs"
        installer.install_skill(dest)
        for rel in (
            "SKILL.md",
            "README.md",
            "LICENSE",
            "references/templates.md",
            "scripts/verify_specs.py",
            "scripts/install.py",
            "tests/test_verify_specs.py",
            "tests/test_install.py",
            "evals/rubric.md",
            "hooks/pre-commit",
            "hooks/README.md",
        ):
            self.assertTrue((dest / rel).is_file(), rel)
        self.assertIn("MIT License", (dest / "LICENSE").read_text(encoding="utf-8"))
        self.assertFalse(any(dest.rglob("__pycache__")))
        self.assertFalse((dest / ".github").exists())

    def test_install_refuses_existing_without_force_and_replaces_with_force(self) -> None:
        dest = self.root / "skills" / "arc-specs"
        installer.install_skill(dest)
        (dest / "stale.txt").write_text("old", encoding="utf-8")
        with self.assertRaises(installer.InstallError):
            installer.install_skill(dest)
        installer.install_skill(dest, force=True)
        self.assertFalse((dest / "stale.txt").exists())
        self.assertTrue((dest / "SKILL.md").is_file())
        self.assertFalse(any(dest.parent.glob(".arc-specs-*")))

    def test_install_refuses_foreign_non_empty_directory_even_with_force(self) -> None:
        dest = self.root / "foreign"
        dest.mkdir()
        (dest / "notes.txt").write_text("keep me", encoding="utf-8")
        with self.assertRaises(installer.InstallError):
            installer.install_skill(dest, force=True)
        self.assertEqual((dest / "notes.txt").read_text(encoding="utf-8"), "keep me")
        self.assertFalse((dest / "SKILL.md").exists())

    def test_install_accepts_empty_directory(self) -> None:
        dest = self.root / "empty-skill"
        dest.mkdir()
        installer.install_skill(dest)
        self.assertTrue((dest / "SKILL.md").is_file())

    def test_install_refuses_dangerous_target(self) -> None:
        with self.assertRaises(installer.InstallError):
            installer.check_skill_target(Path.cwd(), force=True)
        with self.assertRaises(installer.InstallError):
            installer.check_skill_target(Path.home(), force=True)
        with self.assertRaises(installer.InstallError):
            installer.check_skill_target(installer.source_root(), force=True)

    def test_hook_install_bakes_validator_path(self) -> None:
        project = self.make_project()
        dest = self.root / "skills" / "arc-specs"
        installer.install_skill(dest)
        validator = dest / "scripts" / "verify_specs.py"
        hook_path, backup = installer.install_hook(project, validator)
        self.assertIsNone(backup)
        self.assertEqual(hook_path, (project / ".git" / "hooks" / "pre-commit").resolve())
        content = hook_path.read_text(encoding="utf-8")
        self.assertIn(installer.HOOK_MARKER, content)
        self.assertNotIn(installer.HOOK_PLACEHOLDER, content)
        self.assertIn(validator.resolve().as_posix().replace("'", "'\"'\"'"), content)
        self.assertNotIn("\r\n", content)
        if os.name != "nt":
            self.assertTrue(os.access(hook_path, os.X_OK))

    def test_hook_install_creates_missing_hooks_directory(self) -> None:
        project = self.root / "project"
        (project / ".git").mkdir(parents=True)
        validator = self.root / "verify_specs.py"
        validator.write_text("# placeholder validator\n", encoding="utf-8")
        hook_path, _ = installer.install_hook(project, validator)
        self.assertTrue(hook_path.is_file())

    def test_hook_refuses_foreign_without_force_and_backs_up_with_force(self) -> None:
        project = self.make_project()
        hook_path = project / ".git" / "hooks" / "pre-commit"
        hook_path.write_text("#!/bin/sh\necho old hook\n", encoding="utf-8")
        validator = self.root / "verify_specs.py"
        validator.write_text("# placeholder validator\n", encoding="utf-8")

        with self.assertRaises(installer.InstallError):
            installer.install_hook(project, validator)
        self.assertIn("echo old hook", hook_path.read_text(encoding="utf-8"))

        installed, backup = installer.install_hook(project, validator, force=True)
        self.assertEqual(installed, hook_path.resolve())
        self.assertIsNotNone(backup)
        assert backup is not None
        self.assertTrue(backup.name.startswith("pre-commit.arc-specs-backup"))
        self.assertIn("echo old hook", backup.read_text(encoding="utf-8"))
        self.assertIn(installer.HOOK_MARKER, hook_path.read_text(encoding="utf-8"))

        again, no_backup = installer.install_hook(project, validator)
        self.assertEqual(again, hook_path.resolve())
        self.assertIsNone(no_backup)

    def test_hook_numbered_backup_when_default_backup_exists(self) -> None:
        project = self.make_project()
        hook_path = project / ".git" / "hooks" / "pre-commit"
        hook_path.write_text("#!/bin/sh\necho old hook\n", encoding="utf-8")
        (hook_path.parent / "pre-commit.arc-specs-backup").write_text("earlier backup", encoding="utf-8")
        validator = self.root / "verify_specs.py"
        validator.write_text("# placeholder validator\n", encoding="utf-8")
        _, backup = installer.install_hook(project, validator, force=True)
        self.assertIsNotNone(backup)
        assert backup is not None
        self.assertEqual(backup.name, "pre-commit.arc-specs-backup.1")
        self.assertIn("echo old hook", backup.read_text(encoding="utf-8"))

    def test_hook_supports_git_worktree_file(self) -> None:
        project = self.root / "worktree"
        project.mkdir()
        git_dir = self.root / "real-git" / "worktrees" / "wt"
        git_dir.mkdir(parents=True)
        (project / ".git").write_text(f"gitdir: {git_dir.as_posix()}\n", encoding="utf-8")
        self.assertEqual(installer.resolve_git_hooks_dir(project), (git_dir / "hooks").resolve())

    def test_hook_rejects_non_git_project(self) -> None:
        project = self.root / "not-a-repo"
        project.mkdir()
        with self.assertRaises(installer.InstallError):
            installer.install_hook(project, self.root / "verify_specs.py")

    def test_render_hook_escapes_single_quote(self) -> None:
        validator = self.root / "it's" / "verify_specs.py"
        rendered = installer.render_hook(validator)
        self.assertNotIn(installer.HOOK_PLACEHOLDER, rendered)
        self.assertIn("'\"'\"'", rendered)

    def test_cli_dry_run_writes_nothing(self) -> None:
        script = SCRIPTS_DIR / "install.py"
        dest = self.root / "dry-run-skill"
        result = subprocess.run(
            [sys.executable, str(script), "--dest", str(dest), "--dry-run"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Dry run", result.stdout)
        self.assertFalse(dest.exists())

    def test_cli_install_and_hook(self) -> None:
        script = SCRIPTS_DIR / "install.py"
        dest = self.root / "cli-skills" / "arc-specs"
        project = self.make_project("cli-project")
        result = subprocess.run(
            [sys.executable, str(script), "--dest", str(dest), "--hook", str(project)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Installed Arc Specs", result.stdout)
        self.assertTrue((dest / "scripts" / "verify_specs.py").is_file())
        hook = project / ".git" / "hooks" / "pre-commit"
        self.assertIn(installer.HOOK_MARKER, hook.read_text(encoding="utf-8"))

        again = subprocess.run(
            [sys.executable, str(script), "--dest", str(dest), "--hook", str(project)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(again.returncode, 1)
        self.assertIn("--force", again.stderr)

        forced = subprocess.run(
            [sys.executable, str(script), "--dest", str(dest), "--hook", str(project), "--force"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(forced.returncode, 0, forced.stderr)

    def test_cli_requires_destination(self) -> None:
        script = SCRIPTS_DIR / "install.py"
        result = subprocess.run(
            [sys.executable, str(script)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("Choose a destination", result.stderr)

    def test_cli_installed_package_is_runnable(self) -> None:
        script = SCRIPTS_DIR / "install.py"
        dest = self.root / "installed" / "arc-specs"
        result = subprocess.run(
            [sys.executable, str(script), "--dest", str(dest)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        run = subprocess.run(
            [sys.executable, str(dest / "scripts" / "verify_specs.py"), "--profile", "quick", "--root", str(dest)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("VERIFICATION PASSED", run.stdout)


@unittest.skipUnless(SHELL and GIT, "requires git and a POSIX shell")
class HookExecutionTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.project = self.root / "project"
        self.project.mkdir()
        subprocess.run(
            [GIT, "init", "-q", str(self.project)],
            check=True,
            capture_output=True,
            text=True,
        )
        dest = self.root / "skills" / "arc-specs"
        installer.install_skill(dest)
        self.hook, _ = installer.install_hook(self.project, dest / "scripts" / "verify_specs.py")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write_docs(self, files: dict[str, str]) -> None:
        for rel, text in files.items():
            path = self.project / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")

    def run_hook(self) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env.pop("ARC_SPECS_VALIDATOR", None)
        return subprocess.run(
            [SHELL, str(self.hook)],
            cwd=self.project,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_hook_skips_when_core_docs_absent(self) -> None:
        result = self.run_hook()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.strip(), "")
        self.assertEqual(result.stderr.strip(), "")

    def test_hook_passes_valid_standard_docs(self) -> None:
        self.write_docs(valid_files())
        result = self.run_hook()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("ARC-SPECS VERIFICATION PASSED", result.stdout)
        self.assertIn("profile=standard", result.stdout)

    def test_hook_fails_invalid_docs(self) -> None:
        files = valid_files()
        files["docs/SPEC.md"] = files["docs/SPEC.md"].replace("| DEC-01 |", "| DEC-99 |")
        self.write_docs(files)
        result = self.run_hook()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("ARC-SPECS VERIFICATION FAILED", result.stdout + result.stderr)

    def test_hook_detects_full_ui_deploy_and_evidence_docs(self) -> None:
        self.write_docs(full_files(include_nav=True, include_evidence=True))
        result = self.run_hook()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("ARC-SPECS VERIFICATION PASSED", result.stdout)
        self.assertIn("profile=full", result.stdout)


if __name__ == "__main__":
    unittest.main()
