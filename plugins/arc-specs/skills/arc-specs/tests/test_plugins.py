"""Tests for Arc Specs plugin packages and marketplace catalogs (stdlib only)."""

from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
ROOT = TESTS_DIR.parent
SCRIPTS_DIR = ROOT / "scripts"
for _path in (str(TESTS_DIR), str(SCRIPTS_DIR)):
    if _path not in sys.path:
        sys.path.insert(0, _path)
import build_plugins  # noqa: E402

installer = build_plugins.installer

HAS_PLUGINS = (
    (ROOT / "plugins" / "arc-specs" / "plugin.json").is_file()
    and (ROOT / ".claude-plugin" / "marketplace.json").is_file()
    and (ROOT / ".agents" / "plugins" / "marketplace.json").is_file()
)

AUTHOR = "Chethan Kumar Jagadish Ulavi"
PLUGIN_NAMES = [
    "arc-specs",
    "arc-specs-cloud",
    "arc-specs-ponytail",
    "arc-specs-find-skills",
    "arc-specs-prompt-translator",
]
EXPECTED_SKILLS = {
    "arc-specs": ["arc-specs"],
    "arc-specs-cloud": ["arc-specs-cloud"],
    "arc-specs-ponytail": ["arc-specs-ponytail"],
    "arc-specs-find-skills": ["arc-specs-find-skills"],
    "arc-specs-prompt-translator": ["arc-specs-prompt-translator"],
}
EXPECTED_ROLES = {
    "arc-specs": "required",
    "arc-specs-cloud": "cloud",
    "arc-specs-ponytail": "integration",
    "arc-specs-find-skills": "integration",
    "arc-specs-prompt-translator": "integration",
}
PORTABLE_KEYS = {
    "$schema",
    "name",
    "version",
    "displayName",
    "description",
    "author",
    "homepage",
    "repository",
    "license",
    "privacyPolicyUrl",
    "termsOfServiceUrl",
    "keywords",
    "extensions",
}
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9.-]*$")
IGNORE_NAMES = {"__pycache__", ".git", ".pytest_cache", ".mypy_cache", ".DS_Store"}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    normalized = text.replace("\r\n", "\n")
    if not normalized.startswith("---\n"):
        raise AssertionError("SKILL.md must start with YAML frontmatter")
    end = normalized.find("\n---\n", 4)
    if end == -1:
        raise AssertionError("SKILL.md frontmatter is not closed")
    fields: dict[str, str] = {}
    for line in normalized[4:end].splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    return fields, normalized[end + len("\n---\n") :].lstrip("\n")


def files_under(base: Path) -> dict[str, bytes]:
    return {
        path.relative_to(base).as_posix(): path.read_bytes()
        for path in sorted(base.rglob("*"))
        if path.is_file()
    }


def source_package_files() -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    for item in installer.PACKAGE_ITEMS:
        source = ROOT / item
        if source.is_dir():
            for path in sorted(source.rglob("*")):
                if not path.is_file():
                    continue
                parts = path.relative_to(ROOT).parts
                if any(part in IGNORE_NAMES for part in parts) or path.suffix in {".pyc", ".pyo"}:
                    continue
                files[path.relative_to(ROOT).as_posix()] = path.read_bytes()
        else:
            files[item] = source.read_bytes()
    return files


@unittest.skipUnless(HAS_PLUGINS, "plugin catalogs live at the repository root, not in an installed skill copy")
class PluginPackageTests(unittest.TestCase):
    def plugin_dir(self, name: str) -> Path:
        return ROOT / "plugins" / name

    def test_claude_marketplace_catalog(self) -> None:
        marketplace = load_json(ROOT / ".claude-plugin" / "marketplace.json")
        self.assertEqual(marketplace["name"], build_plugins.MARKETPLACE_NAME)
        self.assertEqual(marketplace["owner"]["name"], AUTHOR)
        self.assertTrue(marketplace["description"])
        entries = {entry["name"]: entry for entry in marketplace["plugins"]}
        self.assertEqual(list(entries), PLUGIN_NAMES)
        for name, entry in entries.items():
            self.assertEqual(entry["source"], f"./plugins/{name}")
            self.assertEqual(entry["category"], EXPECTED_ROLES[name])
            self.assertTrue(entry["description"])
            self.assertNotIn("version", entry)  # avoid entry/manifest version drift warnings
            self.assertTrue((ROOT / entry["source"] / "plugin.json").is_file())

    def test_codex_marketplace_catalog(self) -> None:
        marketplace = load_json(ROOT / ".agents" / "plugins" / "marketplace.json")
        self.assertEqual(marketplace["name"], build_plugins.MARKETPLACE_NAME)
        self.assertEqual(marketplace["interface"]["displayName"], "Arc Specs")
        entries = {entry["name"]: entry for entry in marketplace["plugins"]}
        self.assertEqual(list(entries), PLUGIN_NAMES)
        for name, entry in entries.items():
            self.assertEqual(entry["source"], {"source": "local", "path": f"./plugins/{name}"})
            self.assertEqual(entry["policy"], {"installation": "AVAILABLE", "authentication": "ON_INSTALL"})
            self.assertEqual(entry["category"], "Productivity")
            self.assertTrue((ROOT / entry["source"]["path"] / "plugin.json").is_file())

    def test_portable_manifests_follow_agent_plugins_schema(self) -> None:
        for name in PLUGIN_NAMES:
            with self.subTest(plugin=name):
                manifest = load_json(self.plugin_dir(name) / "plugin.json")
                self.assertEqual(set(manifest) - PORTABLE_KEYS, set())
                self.assertEqual(manifest["$schema"], "https://agent-plugins.org/schemas/1.1.0/plugin.schema.json")
                self.assertEqual(manifest["name"], name)
                self.assertRegex(name, NAME_RE)
                self.assertFalse(name.endswith((".", "-")))
                self.assertNotIn("--", name)
                self.assertNotIn("..", name)
                self.assertEqual(manifest["version"], build_plugins.VERSION)
                self.assertEqual(manifest["license"], "MIT")
                self.assertEqual(manifest["author"]["name"], AUTHOR)
                self.assertEqual(manifest["author"]["url"], "https://github.com/Chethankumar443")
                self.assertTrue(manifest["description"])
                self.assertTrue(manifest["displayName"])
                self.assertEqual(manifest["keywords"], list(manifest["keywords"]))
                self.assertTrue(manifest["keywords"])

    def test_claude_manifests_and_dependencies(self) -> None:
        for name in PLUGIN_NAMES:
            with self.subTest(plugin=name):
                manifest = load_json(self.plugin_dir(name) / ".claude-plugin" / "plugin.json")
                self.assertEqual(manifest["name"], name)
                self.assertEqual(manifest["version"], build_plugins.VERSION)
                self.assertEqual(manifest["license"], "MIT")
                self.assertEqual(manifest["author"]["name"], AUTHOR)
                self.assertTrue(manifest["description"])
                self.assertTrue(manifest["defaultEnabled"])
                self.assertNotIn("hooks", manifest)
                self.assertNotIn("mcpServers", manifest)
                if name == "arc-specs":
                    self.assertEqual(manifest.get("dependencies", []), [])
                else:
                    self.assertEqual(manifest["dependencies"], ["arc-specs"])

    def test_skills_have_valid_frontmatter_and_expected_names(self) -> None:
        for name in PLUGIN_NAMES:
            skill_root = self.plugin_dir(name) / "skills"
            with self.subTest(plugin=name):
                directories = sorted(p.name for p in skill_root.iterdir() if p.is_dir())
                self.assertEqual(directories, EXPECTED_SKILLS[name])
                for skill in directories:
                    skill_file = skill_root / skill / "SKILL.md"
                    self.assertTrue(skill_file.is_file(), skill_file)
                    fields, body = parse_frontmatter(skill_file.read_text(encoding="utf-8"))
                    self.assertEqual(fields.get("name"), skill)
                    description = fields.get("description", "")
                    self.assertTrue(description)
                    self.assertLessEqual(len(description), 1024)
                    self.assertTrue(body.strip())

    def test_core_payload_matches_source_package(self) -> None:
        skill_root = self.plugin_dir("arc-specs") / "skills" / "arc-specs"
        actual = files_under(skill_root)
        expected = source_package_files()
        self.assertEqual(sorted(actual), sorted(expected))
        for rel, content in expected.items():
            self.assertEqual(actual[rel], content, rel)
        for rel in (
            "SKILL.md",
            "README.md",
            "LICENSE",
            "references/workflow.md",
            "references/templates.md",
            "scripts/verify_specs.py",
            "scripts/install.py",
            "scripts/build_plugins.py",
            "hooks/pre-commit",
        ):
            self.assertIn(rel, actual)

    def test_cloud_payload_matches_source_except_cloud_skill(self) -> None:
        skill_root = self.plugin_dir("arc-specs-cloud") / "skills" / "arc-specs-cloud"
        actual = files_under(skill_root)
        expected = source_package_files()
        self.assertEqual(sorted(actual), sorted(expected))
        for rel, content in expected.items():
            if rel == "SKILL.md":
                continue
            self.assertEqual(actual[rel], content, rel)

        core_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        core_fields, core_body = parse_frontmatter(core_text)
        cloud_fields, cloud_body = parse_frontmatter(actual["SKILL.md"].decode("utf-8"))
        self.assertEqual(cloud_fields["name"], "arc-specs-cloud")
        self.assertIn("Cloud edition", cloud_fields["description"])
        self.assertTrue(cloud_fields["description"].endswith(core_fields["description"]))
        self.assertTrue(cloud_body.startswith("# Arc Specs (Cloud Edition)\n"))
        self.assertIn("## Cloud Session Rules", cloud_body)
        self.assertIn("Never install hooks, skills, plugins, or dependencies.", cloud_body)
        tail = core_body.split("\n", 1)[1]
        self.assertTrue(cloud_body.endswith(tail))

    def test_integration_skills_keep_command_policy_and_no_auto_install(self) -> None:
        expectations = {
            "arc-specs-ponytail": ("ponytail", "ponytail-audit", "ponytail-review", "ponytail-task-to-pr"),
            "arc-specs-find-skills": ("find-skills", "SKILLS_MANIFEST.md", "Quick"),
            "arc-specs-prompt-translator": ("prompt-translator", "Raw-to-Pro", "command policy"),
        }
        for name, needles in expectations.items():
            with self.subTest(plugin=name):
                _, body = parse_frontmatter(
                    (self.plugin_dir(name) / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
                )
                lowered = body.lower()
                for needle in needles:
                    self.assertIn(needle, body)
                self.assertIn("never install", lowered)
                self.assertIn("read-only git", lowered)
                fallback_phrase = {
                    "arc-specs-ponytail": "inline fallback",
                    "arc-specs-prompt-translator": "inline",
                }.get(name)
                if fallback_phrase:
                    self.assertIn(fallback_phrase, lowered)
                else:
                    self.assertIn("workflow without repeating", lowered)

    def test_plugins_have_no_registered_hooks_mcp_or_binaries(self) -> None:
        for name in PLUGIN_NAMES:
            plugin = self.plugin_dir(name)
            with self.subTest(plugin=name):
                self.assertFalse((plugin / "hooks").exists())
                self.assertFalse((plugin / "bin").exists())
                self.assertFalse((plugin / "mcp.json").exists())
                self.assertFalse((plugin / ".mcp.json").exists())
                for path in plugin.rglob("*.pyc"):
                    self.fail(f"unexpected compiled file: {path}")

    def test_author_attribution_across_license_readme_and_plugins(self) -> None:
        license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("MIT License", license_text)
        self.assertIn(f"Copyright (c) 2026 {AUTHOR}", license_text)
        self.assertNotIn("Arc Specs contributors", license_text)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(AUTHOR, readme)
        self.assertIn("https://github.com/Chethankumar443", readme)
        for name in PLUGIN_NAMES:
            plugin_readme = (self.plugin_dir(name) / "README.md").read_text(encoding="utf-8")
            self.assertIn(AUTHOR, plugin_readme)
            self.assertEqual((self.plugin_dir(name) / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())

    def test_generated_plugins_are_in_sync(self) -> None:
        self.assertEqual(build_plugins.check(ROOT), [])
        self.assertEqual(build_plugins.main(["--check"]), 0)

    def test_diff_trees_detects_drift(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            expected = base / "expected"
            actual = base / "actual"
            for target in (expected, actual):
                for rel in ("plugins/a/plugin.json", ".claude-plugin/marketplace.json", ".agents/plugins/marketplace.json"):
                    path = target / rel
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text("{}\n", encoding="utf-8")
            self.assertEqual(build_plugins.diff_trees(expected, actual), [])

            (actual / "plugins" / "a" / "plugin.json").write_text("{}\n\n", encoding="utf-8")
            (actual / "plugins" / "a" / "extra.txt").write_text("x", encoding="utf-8")
            (expected / "plugins" / "a" / "missing.txt").write_text("x", encoding="utf-8")
            problems = build_plugins.diff_trees(expected, actual)
            self.assertIn("out of date: plugins/a/plugin.json", problems)
            self.assertIn("unexpected: plugins/a/extra.txt", problems)
            self.assertIn("missing: plugins/a/missing.txt", problems)


if __name__ == "__main__":
    unittest.main()
