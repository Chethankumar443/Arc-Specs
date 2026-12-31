"""Tests for the Arc Specs validator (Python standard library only)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))
import verify_specs as vs  # noqa: E402


def clean(text: str) -> str:
    return textwrap.dedent(text).lstrip()


DECISIONS = clean(
    """
    # Decisions

    ## 1. Original Raw Prompt

    - Timestamp: 2026-12-30 14:00
    - Raw User Input (redacted if needed):

    > Build a URL shortener for one internal team.

    ## 2. Converted Structured Specification

    - Domain: API
    - Problem: The team needs short, stable links to internal resources.
    - Core capabilities: create a short link; redirect to its target.

    ### Assumptions and Open Questions

    | ID | Item | Kind | Resolution or revisit trigger |
    | :--- | :--- | :--- | :--- |
    | AS-01 | One internal team uses a single-node deployment. | Assumption | Default single node; revisit if traffic or availability needs grow. |

    ## 3. Glossary and Locked Decisions

    ### Glossary

    | Term | Meaning |
    | :--- | :--- |
    | ShortLink | A managed mapping from a short code to one target URL. |

    ### Locked Decisions

    | ID | Decision | Rationale | Requirements |
    | :--- | :--- | :--- | :--- |
    | DEC-01 | Use SQLite for link storage. | Single-node scope does not need another service. | FR-01, NFR-01 |
    | DEC-02 | Keep the command name lowercase. | Matches the project naming convention. | none - no requirement impact |

    ## 4. Change Log

    | Entry | Timestamp | Change | Decision |
    | :--- | :--- | :--- | :--- |
    | LOG-01 | 2026-12-30 14:00 | Initial standard plan generated. | DEC-01 |
    """
)

SPEC = clean(
    """
    # Specification: URL Shortener

    ## Problem and Users

    One internal team needs short, stable links that redirect to internal resources.

    ## Goals and Non-Goals

    - Goals: create one short link and redirect it correctly.
    - Non-Goals: analytics, custom domains, and multi-region deployment.

    ## Functional Requirements

    | ID | Requirement | Acceptance criterion | Decisions |
    | :--- | :--- | :--- | :--- |
    | FR-01 | Create a short link for a valid target URL. | A valid target returns a unique short code that redirects to it. | DEC-01 |

    ## Non-Functional and Negative Requirements

    | ID | Requirement | Verification | Decisions |
    | :--- | :--- | :--- | :--- |
    | NFR-01 | Link creation must respond within 200 ms on the reference laptop. | Latency assertion in tests/test_links.py. | DEC-01 |

    ## Success Measures

    The reference workflow creates and resolves a link without manual database edits.
    """
)

PLAN = clean(
    """
    # Plan: URL Shortener

    ## Approach and Architecture

    A small HTTP service stores links in SQLite and redirects by short code.

    ```mermaid
    flowchart LR
      User["User"] --> API["HTTP Service"]
      API --> DB["SQLite"]
    ```

    ## Alternatives and Risks

    | Option or risk | Assessment | Decision or mitigation |
    | :--- | :--- | :--- |
    | SQLite storage | Simple single-node storage with no extra service. | Chosen for version one. |
    | Concurrent writers | SQLite write contention under load. | Single team and low write volume; revisit if write latency exceeds budget. |

    ## Affected Components and Contracts

    `app.py` owns route handlers and the `POST /links` plus `GET /{code}` contracts.

    ## Tasks

    | Task | Requirements | Status | Depends on | Files | Verification |
    | :--- | :--- | :--- | :--- | :--- | :--- |
    | T-01 | FR-01, NFR-01 | Not started | none - first task | `app.py`, `tests/test_links.py` | `python -m unittest` |

    ## Test Mapping

    | Requirement | Test | Type |
    | :--- | :--- | :--- |
    | FR-01 | `tests/test_links.py::test_create_link` | unit |
    | NFR-01 | `tests/test_links.py::test_latency_budget` | benchmark |

    ## Rollout and Rollback

    Deploy the single service, check `GET /health`, and roll back by restoring the previous build and database file.
    """
)

PHASE_GATES = clean(
    """
    ## Phase Gates

    | Phase | Exit criteria | Status | Evidence |
    | :--- | :--- | :--- | :--- |
    | 1. Spec and architecture lock | Validator passes with zero issues; decisions and requirements are linked. | Not started | none - gate not run yet |
    | 2. Core build and unit coverage | Core FR/NFR test rows pass in user-run checks. | Not started | none - gate not run yet |
    | 3. Integration and regression | `docs/TESTING.md` regression groups pass. | Not started | none - gate not run yet |
    | 4. Deployment and handover | `docs/DEPLOYMENT.md` checks and rollback are confirmed. | Not started | none - gate not run yet |
    """
)

FULL_PLAN = PLAN + "\n\n" + PHASE_GATES

TESTING = clean(
    """
    # Testing

    ## Strategy

    Unit tests cover link creation, redirects, and the latency budget; one integration test covers the HTTP boundary.

    ## Regression Groups

    | Change Area | Required Suites |
    | :--- | :--- |
    | Link creation contract | tests/test_links.py |

    ## Commands

    - `python -m unittest`
    - `python -m compileall app.py`
    """
)

NAVIGATION = clean(
    """
    # Navigation

    ## Routes

    | Route | Screen | Guard |
    | :--- | :--- | :--- |
    | / | Link form | None |

    ## Shared Component Coupling

    | Shared Component | Used By | State Source | Regression Suite |
    | :--- | :--- | :--- | :--- |
    | Link form | / | page-local state | tests/test_links.py |
    """
)

DEPLOYMENT = clean(
    """
    # Deployment

    ## Environments

    One staging environment and one production environment use separate database files.

    ## Release Steps

    Build the service, back up the database, deploy, and request the health endpoint.

    ## Health Checks and Rollback

    `GET /health` must return 200. Roll back to the previous build and restore the database backup if it fails.

    ## Handover

    The service owner keeps this runbook updated; known limit: single-node availability only.
    """
)

EVIDENCE = clean(
    """
    # Evidence

    ## Verification Results

    | ID | Requirement | Task | Command | Observed result | Result | Reported at |
    | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
    | EV-01 | FR-01 | T-01 | `python -m unittest` | Ran 12 tests in 0.5s, OK | Pass | 2026-12-30 15:00 |
    """
)

AGENTS = clean(
    """
    # Project Agent Rules

    ## Source of Truth

    - Product and acceptance criteria: `docs/SPEC.md`
    - Active build plan and tests: `docs/PLAN.md`
    - Locked decisions: `docs/DECISIONS.md`

    ## Working Rules

    - Make the smallest complete change; no unrequested features or dependencies.
    - Read the active plan and relevant decisions before editing.
    - Never cut validation, security, accessibility, or data-loss handling.

    ## Verification

    - Commands for the user: `python -m unittest`.
    - Do not run them; report unverified until the user reports output.
    """
)

EXTRA_DOC = clean(
    """
    # Threat Model

    ## Threats

    An attacker could guess short codes and enumerate internal links.

    ## Mitigations

    Use unpredictable codes and rate-limit enumeration attempts.
    """
)


def valid_files() -> dict[str, str]:
    return {
        "docs/DECISIONS.md": DECISIONS,
        "docs/SPEC.md": SPEC,
        "docs/PLAN.md": PLAN,
    }


def full_files(include_nav: bool = True, include_evidence: bool = False) -> dict[str, str]:
    files = valid_files()
    files["docs/PLAN.md"] = FULL_PLAN
    files["docs/TESTING.md"] = TESTING
    files["docs/DEPLOYMENT.md"] = DEPLOYMENT
    files["AGENTS.md"] = AGENTS
    if include_nav:
        files["docs/NAVIGATION.md"] = NAVIGATION
    if include_evidence:
        files["docs/EVIDENCE.md"] = EVIDENCE
    return files


class ValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.write_files(valid_files())

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write_files(self, files: dict[str, str]) -> None:
        for rel, text in files.items():
            path = self.root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")

    def read(self, rel: str) -> str:
        return (self.root / rel).read_text(encoding="utf-8")

    def replace_in(self, rel: str, old: str, new: str) -> None:
        text = self.read(rel)
        self.assertIn(old, text, f"fixture text not found in {rel}: {old!r}")
        (self.root / rel).write_text(text.replace(old, new, 1), encoding="utf-8")

    def codes(self, **kwargs) -> list[str]:
        return [issue.code for issue in vs.validate_repo(self.root, **kwargs)]

    def test_standard_valid(self) -> None:
        self.assertEqual(vs.validate_repo(self.root, "standard"), [])

    def test_full_ui_deploy_valid(self) -> None:
        self.write_files(full_files())
        self.assertEqual(vs.validate_repo(self.root, "full", ui=True, deploy=True), [])

    def test_quick_needs_no_files(self) -> None:
        empty = self.root / "empty"
        empty.mkdir()
        self.assertEqual(vs.validate_repo(empty, "quick"), [])

    def test_full_requires_phase_gates(self) -> None:
        self.write_files(full_files())
        self.replace_in("docs/PLAN.md", PHASE_GATES, "")
        issues = vs.validate_repo(self.root, "full", ui=True, deploy=True)
        self.assertIn(("HEADING-MISSING", "docs/PLAN.md"), [(issue.code, issue.path) for issue in issues])

    def test_full_requires_phase_gates_table(self) -> None:
        self.write_files(full_files())
        self.replace_in("docs/PLAN.md", PHASE_GATES, "## Phase Gates\n\nNo table here yet.\n")
        issues = vs.validate_repo(self.root, "full", ui=True, deploy=True)
        self.assertIn(("TABLE-MISSING", "docs/PLAN.md"), [(issue.code, issue.path) for issue in issues])

    def test_unknown_profile_raises(self) -> None:
        with self.assertRaises(ValueError):
            vs.validate_repo(self.root, "enterprise")

    def test_missing_required_file(self) -> None:
        (self.root / "docs/PLAN.md").unlink()
        self.assertIn("MISSING-FILE", self.codes())

    def test_wrong_heading_order(self) -> None:
        self.replace_in("docs/DECISIONS.md", "## 1. Original Raw Prompt", "## 1. Temp")
        self.replace_in("docs/DECISIONS.md", "## 2. Converted Structured Specification", "## 2. Original Raw Prompt")
        self.replace_in("docs/DECISIONS.md", "## 1. Temp", "## 1. Converted Structured Specification")
        codes = self.codes()
        self.assertIn("HEADING-ORDER", codes)
        self.assertNotIn("HEADING-MISSING", codes)

    def test_duplicate_section(self) -> None:
        extra = clean(
            """
            ## 4. Change Log

            | Entry | Timestamp | Change | Decision |
            | :--- | :--- | :--- | :--- |
            | LOG-02 | 2026-12-30 15:00 | Duplicate section. | DEC-01 |
            """
        )
        (self.root / "docs/DECISIONS.md").write_text(self.read("docs/DECISIONS.md") + "\n" + extra, encoding="utf-8")
        self.assertIn("HEADING-DUP", self.codes())

    def test_empty_prose_section_is_rejected(self) -> None:
        self.replace_in(
            "docs/SPEC.md",
            "The reference workflow creates and resolves a link without manual database edits.",
            "",
        )
        issues = vs.validate_repo(self.root, "standard")
        self.assertIn(("SECTION-EMPTY", "docs/SPEC.md"), [(issue.code, issue.path) for issue in issues])

    def test_duplicate_fr_id(self) -> None:
        row = "| FR-01 | Create a short link for a valid target URL. | A valid target returns a unique short code that redirects to it. | DEC-01 |"
        self.replace_in("docs/SPEC.md", row, row + "\n| FR-01 | Duplicate requirement. | Duplicate link. | DEC-01 |")
        self.assertIn("ID-DUP", self.codes())

    def test_missing_assumptions_table(self) -> None:
        text = self.read("docs/DECISIONS.md")
        start = text.index("### Assumptions and Open Questions")
        end = text.index("## 3. Glossary and Locked Decisions")
        (self.root / "docs/DECISIONS.md").write_text(text[:start] + text[end:], encoding="utf-8")
        issues = vs.validate_repo(self.root, "standard")
        self.assertIn(("TABLE-MISSING", "docs/DECISIONS.md"), [(issue.code, issue.path) for issue in issues])

    def test_invalid_assumption_kind(self) -> None:
        self.replace_in("docs/DECISIONS.md", "| Assumption |", "| Maybe |")
        self.assertIn("ASSUMPTION-KIND", self.codes())

    def test_duplicate_assumption_id(self) -> None:
        row = "| AS-01 | One internal team uses a single-node deployment. | Assumption | Default single node; revisit if traffic or availability needs grow. |"
        self.replace_in(
            "docs/DECISIONS.md",
            row,
            row + "\n| AS-01 | Duplicate assumption. | Assumption | Duplicate row. |",
        )
        self.assertIn("ID-DUP", self.codes())

    def test_dec_without_requirement_link(self) -> None:
        self.replace_in(
            "docs/DECISIONS.md",
            "| DEC-02 | Keep the command name lowercase. | Matches the project naming convention. | none - no requirement impact |",
            "| DEC-02 | Keep the command name lowercase. | Matches the project naming convention. |  |",
        )
        codes = self.codes()
        self.assertIn("DEC-NO-LINK", codes)
        self.assertIn("FIELD-EMPTY", codes)

    def test_dec_link_must_be_symmetric(self) -> None:
        self.replace_in(
            "docs/SPEC.md",
            "| FR-01 | Create a short link for a valid target URL. | A valid target returns a unique short code that redirects to it. | DEC-01 |",
            "| FR-01 | Create a short link for a valid target URL. | A valid target returns a unique short code that redirects to it. | DEC-02 |",
        )
        codes = self.codes()
        self.assertIn("DEC-LINK-ASYMMETRIC", codes)
        self.assertIn("DEC-LINK-NONE", codes)

    def test_change_log_unknown_decision(self) -> None:
        self.replace_in(
            "docs/DECISIONS.md",
            "| LOG-01 | 2026-12-30 14:00 | Initial standard plan generated. | DEC-01 |",
            "| LOG-01 | 2026-12-30 14:00 | Initial standard plan generated. | DEC-99 |",
        )
        self.assertIn("REF-UNKNOWN", self.codes())

    def test_change_log_requires_decision(self) -> None:
        self.replace_in(
            "docs/DECISIONS.md",
            "| LOG-01 | 2026-12-30 14:00 | Initial standard plan generated. | DEC-01 |",
            "| LOG-01 | 2026-12-30 14:00 | Initial standard plan generated. | none |",
        )
        self.assertIn("LOG-NO-DEC", self.codes())

    def test_change_log_timestamp_format(self) -> None:
        self.replace_in(
            "docs/DECISIONS.md",
            "| LOG-01 | 2026-12-30 14:00 | Initial standard plan generated. | DEC-01 |",
            "| LOG-01 | 2026-12-30 | Initial standard plan generated. | DEC-01 |",
        )
        self.assertIn("LOG-TIMESTAMP", self.codes())

    def test_fr_without_task(self) -> None:
        self.replace_in("docs/PLAN.md", "| T-01 | FR-01, NFR-01 | Not started |", "| T-01 | NFR-01 | Not started |")
        self.assertIn("COVER-TASK", self.codes())

    def test_fr_without_test(self) -> None:
        self.replace_in("docs/PLAN.md", "| FR-01 | `tests/test_links.py::test_create_link` | unit |\n", "")
        self.assertIn("COVER-TEST", self.codes())

    def test_dangling_task_requirement(self) -> None:
        self.replace_in("docs/PLAN.md", "| T-01 | FR-01, NFR-01 |", "| T-01 | FR-99 |")
        self.assertIn("REF-UNKNOWN", self.codes())

    def test_dangling_test_requirement(self) -> None:
        self.replace_in(
            "docs/PLAN.md",
            "| NFR-01 | `tests/test_links.py::test_latency_budget` | benchmark |",
            "| NFR-01 | `tests/test_links.py::test_latency_budget` | benchmark |\n| FR-99 | `tests/test_links.py::test_unknown` | unit |",
        )
        self.assertIn("REF-UNKNOWN", self.codes())

    def test_task_must_reference_only_requirements(self) -> None:
        self.replace_in("docs/PLAN.md", "| T-01 | FR-01, NFR-01 |", "| T-01 | DEC-01, FR-01, NFR-01 |")
        self.assertIn("REF-WRONG-TYPE", self.codes())

    def test_invalid_task_status(self) -> None:
        self.replace_in("docs/PLAN.md", "| FR-01, NFR-01 | Not started |", "| FR-01, NFR-01 | Pending |")
        self.assertIn("TASK-STATUS", self.codes())

    def test_unknown_task_dependency(self) -> None:
        self.replace_in("docs/PLAN.md", "| none - first task |", "| T-99 |")
        self.assertIn("REF-UNKNOWN", self.codes())

    def test_self_task_dependency(self) -> None:
        self.replace_in("docs/PLAN.md", "| none - first task |", "| T-01 |")
        self.assertIn("TASK-SELF-DEP", self.codes())

    def test_task_dependency_cycle(self) -> None:
        self.replace_in("docs/PLAN.md", "| none - first task |", "| T-02 |")
        row = "| T-01 | FR-01, NFR-01 | Not started | T-02 | `app.py`, `tests/test_links.py` | `python -m unittest` |"
        extra = "| T-02 | FR-01 | Not started | T-01 | `app.py` | `python -m unittest` |"
        self.replace_in("docs/PLAN.md", row, row + "\n" + extra)
        self.assertIn("TASK-DEP-CYCLE", self.codes())

    def test_task_done_requires_finished_dependencies(self) -> None:
        row = "| T-01 | FR-01, NFR-01 | Not started | none - first task | `app.py`, `tests/test_links.py` | `python -m unittest` |"
        extra = "| T-02 | FR-01 | Done | T-01 | `app.py` | `python -m unittest` |"
        self.replace_in("docs/PLAN.md", row, row + "\n" + extra)
        self.assertIn("TASK-DEP-STATUS", self.codes())

    def test_missing_alternatives_table(self) -> None:
        text = self.read("docs/PLAN.md")
        start = text.index("| Option or risk |")
        end = text.index("## Affected Components and Contracts")
        (self.root / "docs/PLAN.md").write_text(text[:start] + text[end:], encoding="utf-8")
        self.assertIn("TABLE-MISSING", self.codes())

    def test_optional_contracts_overlay_valid(self) -> None:
        section = clean(
            """
            ## Contracts and Data Model

            | Contract | Change | Compatibility | Coverage |
            | :--- | :--- | :--- | :--- |
            | POST /links | Add JSON request and response. | New endpoint; no existing consumers. | tests/test_links.py |
            """
        )
        self.replace_in("docs/PLAN.md", "## Rollout and Rollback", section + "\n\n## Rollout and Rollback")
        self.assertEqual(self.codes(), [])

    def test_optional_contracts_overlay_requires_table(self) -> None:
        self.replace_in(
            "docs/PLAN.md",
            "## Rollout and Rollback",
            "## Contracts and Data Model\n\nNo table here.\n\n## Rollout and Rollback",
        )
        self.assertIn("TABLE-MISSING", self.codes())

    def test_phase_gate_invalid_status(self) -> None:
        self.write_files(full_files())
        self.replace_in("docs/PLAN.md", "| Not started | none - gate not run yet |", "| Green | none - gate not run yet |")
        issues = vs.validate_repo(self.root, "full", ui=True, deploy=True)
        self.assertIn(("PHASE-STATUS", "docs/PLAN.md"), [(issue.code, issue.path) for issue in issues])

    def test_phase_gate_requires_four_rows(self) -> None:
        self.write_files(full_files())
        row = "| 4. Deployment and handover | `docs/DEPLOYMENT.md` checks and rollback are confirmed. | Not started | none - gate not run yet |\n"
        self.replace_in("docs/PLAN.md", row, "")
        issues = vs.validate_repo(self.root, "full", ui=True, deploy=True)
        self.assertIn(("PHASE-ROW-COUNT", "docs/PLAN.md"), [(issue.code, issue.path) for issue in issues])

    def test_phase_gate_pass_requires_evidence(self) -> None:
        self.write_files(full_files())
        self.replace_in("docs/PLAN.md", "| Not started | none - gate not run yet |", "| Pass | none - gate not run yet |")
        issues = vs.validate_repo(self.root, "full", ui=True, deploy=True)
        self.assertIn(("PHASE-EVIDENCE-MISSING", "docs/PLAN.md"), [(issue.code, issue.path) for issue in issues])

    def test_phase_gate_pass_with_passing_evidence_is_valid(self) -> None:
        self.write_files(full_files(include_evidence=True))
        self.replace_in("docs/PLAN.md", "| Not started | none - gate not run yet |", "| Pass | EV-01 |")
        self.assertEqual(vs.validate_repo(self.root, "full", ui=True, deploy=True, evidence=True), [])

    def test_phase_gate_fail_needs_failing_evidence(self) -> None:
        self.write_files(full_files(include_evidence=True))
        self.replace_in("docs/PLAN.md", "| Not started | none - gate not run yet |", "| Fail | EV-01 |")
        issues = vs.validate_repo(self.root, "full", ui=True, deploy=True, evidence=True)
        self.assertIn(("PHASE-EVIDENCE-RESULT", "docs/PLAN.md"), [(issue.code, issue.path) for issue in issues])

    def test_evidence_invalid_result(self) -> None:
        self.write_files({"docs/EVIDENCE.md": EVIDENCE.replace("| Pass |", "| Done |")})
        self.assertIn("EVIDENCE-RESULT", self.codes())

    def test_evidence_invalid_timestamp(self) -> None:
        self.write_files({"docs/EVIDENCE.md": EVIDENCE.replace("| 2026-12-30 15:00 |", "| 2026-12-30 |")})
        self.assertIn("EVIDENCE-TIMESTAMP", self.codes())

    def test_evidence_task_requirement_mismatch(self) -> None:
        self.replace_in("docs/PLAN.md", "| T-01 | FR-01, NFR-01 |", "| T-01 | NFR-01 |")
        self.write_files({"docs/EVIDENCE.md": EVIDENCE})
        self.assertIn("EVIDENCE-TASK-MISMATCH", self.codes())

    def test_evidence_flag_requires_file(self) -> None:
        issues = vs.validate_repo(self.root, "standard", evidence=True)
        self.assertIn(("MISSING-FILE", "docs/EVIDENCE.md"), [(issue.code, issue.path) for issue in issues])

    def test_brownfield_archive_is_ignored(self) -> None:
        archive = clean(
            """
            # Change Summary: export-json

            - Requirements: FR-01
            - Evidence: EV-xx (unreplaced archive text)
            - Result: PLACEHOLDER should not affect active docs.
            """
        )
        self.write_files({"docs/changes/2026-12-30-export-json/SUMMARY.md": archive})
        self.assertEqual(self.codes(), [])

    def test_agents_placeholder_is_scanned(self) -> None:
        text = AGENTS + "\nOwner: <Project Name>\n"
        self.write_files({"AGENTS.md": text})
        issues = vs.validate_repo(self.root, "standard")
        self.assertIn(("PLACEHOLDER", "AGENTS.md"), [(issue.code, issue.path) for issue in issues])

    def test_optional_document_placeholder_is_scanned(self) -> None:
        self.write_files({"docs/NAVIGATION.md": NAVIGATION.replace("Link form | /", "Link form | TBD")})
        codes = self.codes()
        self.assertIn("PLACEHOLDER", codes)

    def test_required_full_document_placeholder_is_scanned(self) -> None:
        self.write_files(full_files())
        self.replace_in("docs/TESTING.md", "Unit tests cover", "Status: TBD\n\nUnit tests cover")
        issues = vs.validate_repo(self.root, "full", ui=True, deploy=True)
        self.assertIn(("PLACEHOLDER", "docs/TESTING.md"), [(issue.code, issue.path) for issue in issues])

    def test_placeholders_in_code_fences_and_inline_code_are_not_flagged(self) -> None:
        block = clean(
            """
            Examples: `<Button>` and `<T>` are code, not placeholders.

            ```tsx
            const Button = () => <Button />;
            function id<T>(value: T): T { return value; }
            ```
            """
        )
        self.replace_in("docs/PLAN.md", "## Alternatives and Risks", block + "\n\n## Alternatives and Risks")
        self.assertEqual(self.codes(), [])

    def test_todo_as_normal_prose_is_not_a_placeholder(self) -> None:
        self.replace_in(
            "docs/SPEC.md",
            "The reference workflow creates and resolves a link without manual database edits.",
            "A later version may add a TODO list for the team; that is normal prose, not a stub.",
        )
        self.assertEqual(self.codes(), [])

    def test_placeholders_in_raw_prompt_are_not_flagged(self) -> None:
        self.replace_in(
            "docs/DECISIONS.md",
            "> Build a URL shortener for one internal team.",
            "> Build a TODO app for <Project Name> with links.",
        )
        self.assertEqual(self.codes(), [])

    def test_unclosed_mermaid_fence(self) -> None:
        (self.root / "docs/PLAN.md").write_text(
            self.read("docs/PLAN.md") + "\n```mermaid\nflowchart TD\n  A[\"Start\"] --> B[\"End\"]\n",
            encoding="utf-8",
        )
        self.assertIn("FENCE-UNCLOSED", self.codes())

    def test_unquoted_mermaid_label_with_special_chars(self) -> None:
        (self.root / "docs/PLAN.md").write_text(
            self.read("docs/PLAN.md") + "\n```mermaid\nflowchart TD\n  A[Step (1)] --> B[End]\n```\n",
            encoding="utf-8",
        )
        self.assertIn("MERMAID-LABEL", self.codes())

    def test_testing_requires_regression_groups_table(self) -> None:
        self.write_files(full_files())
        text = self.read("docs/TESTING.md")
        start = text.index("| Change Area |")
        end = text.index("## Commands")
        (self.root / "docs/TESTING.md").write_text(text[:start] + text[end:], encoding="utf-8")
        issues = vs.validate_repo(self.root, "full", ui=True, deploy=True)
        self.assertIn(("TABLE-MISSING", "docs/TESTING.md"), [(issue.code, issue.path) for issue in issues])

    def test_navigation_requires_routes_table(self) -> None:
        self.write_files(full_files())
        text = self.read("docs/NAVIGATION.md")
        start = text.index("| Route |")
        end = text.index("## Shared Component Coupling")
        (self.root / "docs/NAVIGATION.md").write_text(text[:start] + text[end:], encoding="utf-8")
        issues = vs.validate_repo(self.root, "full", ui=True, deploy=True)
        self.assertIn(("TABLE-MISSING", "docs/NAVIGATION.md"), [(issue.code, issue.path) for issue in issues])

    def test_ui_requires_navigation(self) -> None:
        self.write_files(full_files(include_nav=False))
        issues = vs.validate_repo(self.root, "full", ui=True, deploy=True)
        self.assertIn(("MISSING-FILE", "docs/NAVIGATION.md"), [(issue.code, issue.path) for issue in issues])

    def test_agents_line_budget(self) -> None:
        self.write_files({"AGENTS.md": AGENTS + "\n" + "\n".join("Extra rule line." for _ in range(vs.AGENTS_LINE_LIMIT))})
        self.assertIn("AGENT-BUDGET", self.codes())

    def test_agents_routing_required(self) -> None:
        self.write_files({"AGENTS.md": "# Agent Rules\n\nRun the tests before claiming done.\n"})
        self.assertIn("AGENT-ROUTE", self.codes())

    def test_agents_routing_requires_docs_paths(self) -> None:
        self.write_files({"AGENTS.md": "# Agent Rules\n\nRead SPEC.md, PLAN.md, and DECISIONS.md.\n"})
        self.assertIn("AGENT-ROUTE", self.codes())

    def test_agents_routing_must_be_a_source_of_truth_bullet(self) -> None:
        text = clean(
            """
            # Project Agent Rules

            ## Source of Truth

            Read docs/spec.md, docs/plan.md, and docs/decisions.md before editing.

            ## Working Rules

            Make the smallest complete change.
            """
        )
        self.write_files({"AGENTS.md": text})
        codes = self.codes()
        self.assertIn("AGENT-ROUTE", codes)

    def test_config_extra_document_valid(self) -> None:
        config = {
            "extra_docs": [
                {
                    "path": "docs/THREAT_MODEL.md",
                    "headings": ["Threats", "Mitigations"],
                    "profiles": ["standard"],
                }
            ]
        }
        self.write_files({".arc-specs.json": json.dumps(config), "docs/THREAT_MODEL.md": EXTRA_DOC})
        self.assertEqual(self.codes(), [])

    def test_config_extra_document_missing(self) -> None:
        config = {
            "extra_docs": [
                {
                    "path": "docs/THREAT_MODEL.md",
                    "headings": ["Threats", "Mitigations"],
                    "profiles": ["standard"],
                }
            ]
        }
        self.write_files({".arc-specs.json": json.dumps(config)})
        issues = vs.validate_repo(self.root, "standard")
        self.assertIn(("MISSING-FILE", "docs/THREAT_MODEL.md"), [(issue.code, issue.path) for issue in issues])

    def test_config_invalid_json(self) -> None:
        self.write_files({".arc-specs.json": "{not json"})
        self.assertIn("CONFIG-INVALID", self.codes())

    def test_config_rejects_path_traversal(self) -> None:
        config = {
            "extra_docs": [
                {
                    "path": "../outside.md",
                    "headings": ["Outside"],
                    "profiles": ["standard"],
                }
            ]
        }
        self.write_files({".arc-specs.json": json.dumps(config)})
        self.assertIn("CONFIG-INVALID", self.codes())

    def test_config_rejects_unknown_key(self) -> None:
        self.write_files({".arc-specs.json": json.dumps({"extra_doc": []})})
        self.assertIn("CONFIG-INVALID", self.codes())

    def test_config_rejects_windows_drive_path(self) -> None:
        config = {
            "extra_docs": [
                {
                    "path": "C:/outside.md",
                    "headings": ["Outside"],
                    "profiles": ["standard"],
                }
            ]
        }
        self.write_files({".arc-specs.json": json.dumps(config)})
        self.assertIn("CONFIG-INVALID", self.codes())

    def test_config_overrides_agents_line_limit(self) -> None:
        self.write_files({".arc-specs.json": json.dumps({"agents_line_limit": 5}), "AGENTS.md": AGENTS})
        self.assertIn("AGENT-BUDGET", self.codes())

    def test_cli_exit_codes(self) -> None:
        script = SCRIPT_DIR / "verify_specs.py"

        def run(root: Path, *extra: str) -> subprocess.CompletedProcess[str]:
            return subprocess.run(
                [sys.executable, str(script), "--root", str(root), "--profile", "standard", *extra],
                capture_output=True,
                text=True,
                check=False,
            )

        ok = run(self.root)
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertIn("VERIFICATION PASSED", ok.stdout)

        missing_evidence = run(self.root, "--evidence")
        self.assertEqual(missing_evidence.returncode, 1)
        self.assertIn("docs/EVIDENCE.md", missing_evidence.stderr)

        self.replace_in("docs/PLAN.md", "## Tasks", "## Missing Tasks Section")
        bad = run(self.root)
        self.assertEqual(bad.returncode, 1)
        self.assertIn("VERIFICATION FAILED", bad.stderr)

        missing_root = run(self.root / "does-not-exist")
        self.assertEqual(missing_root.returncode, 2)


if __name__ == "__main__":
    unittest.main()
