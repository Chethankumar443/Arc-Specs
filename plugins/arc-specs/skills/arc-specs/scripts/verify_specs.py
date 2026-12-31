#!/usr/bin/env python3
"""Profile-aware spec validator for Arc Specs v2.3.

Checks structural and table-based traceability. It does not execute tests,
run commands, or judge whether the architecture and requirements are correct.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Iterable

PROFILES = ("quick", "standard", "full")
AGENTS_LINE_LIMIT = 100
TASK_STATUSES = ("Not started", "In progress", "Blocked", "Done")
PHASE_STATUSES = ("Not started", "In progress", "Pass", "Fail")
EVIDENCE_RESULTS = ("Pass", "Fail", "Unverified")
ASSUMPTION_KINDS = ("Assumption", "Clarified", "Deferred", "Open")
TIMESTAMP_RE = re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$")

REQUIRED_HEADINGS = {
    "docs/DECISIONS.md": (
        "Original Raw Prompt",
        "Converted Structured Specification",
        "Glossary and Locked Decisions",
        "Change Log",
    ),
    "docs/SPEC.md": (
        "Problem and Users",
        "Goals and Non-Goals",
        "Functional Requirements",
        "Non-Functional and Negative Requirements",
        "Success Measures",
    ),
    "docs/PLAN.md": (
        "Approach and Architecture",
        "Alternatives and Risks",
        "Affected Components and Contracts",
        "Tasks",
        "Test Mapping",
        "Rollout and Rollback",
    ),
    "docs/TESTING.md": ("Strategy", "Regression Groups", "Commands"),
    "docs/NAVIGATION.md": ("Routes", "Shared Component Coupling"),
    "docs/DEPLOYMENT.md": (
        "Environments",
        "Release Steps",
        "Health Checks and Rollback",
        "Handover",
    ),
    "docs/EVIDENCE.md": ("Verification Results",),
}

PROSE_SECTIONS = {
    "docs/DECISIONS.md": ("Original Raw Prompt", "Converted Structured Specification"),
    "docs/SPEC.md": ("Problem and Users", "Goals and Non-Goals", "Success Measures"),
    "docs/PLAN.md": (
        "Approach and Architecture",
        "Affected Components and Contracts",
        "Rollout and Rollback",
    ),
    "docs/TESTING.md": ("Strategy", "Commands"),
    "docs/DEPLOYMENT.md": (
        "Environments",
        "Release Steps",
        "Health Checks and Rollback",
        "Handover",
    ),
}

DEC_ROW = r"DEC-\d{2,}"
ID_RE = re.compile(r"\b[A-Z]{1,4}-\d{2,}\b")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
TABLE_SEP_RE = re.compile(r"^:?-{3,}:?$")
NUMBERED_HEADING_RE = re.compile(r"^\d+\.\s*")
NONE_RE = re.compile(r"^none\b", re.IGNORECASE)
SUPERSEDES_RE = re.compile(r"\bSupersedes\s+(DEC-\d{2,})\b")
MERMAID_LABEL_RE = re.compile(r'\[([^\]"]+)\]')
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
LEADING_STUB_RE = re.compile(r"^\s*(?:[-*]\s*)?(?:TBD|TODO)\b")
VALUE_STUB_RE = re.compile(r"[:|]\s*(?:TBD|TODO)\b")
PLACEHOLDER_PATTERNS = (
    (LEADING_STUB_RE, "TBD/TODO stub at start of line"),
    (VALUE_STUB_RE, "TBD/TODO stub in a value position"),
    (re.compile(r"\[(?:Insert|FILL IN)\b[^\]]*\]", re.IGNORECASE), "bracketed placeholder"),
    (re.compile(r"<[A-Z][^<>\n]{0,60}>"), "angle-bracket placeholder"),
    (re.compile(r"<your[^<>\n]{0,60}>", re.IGNORECASE), "angle-bracket placeholder"),
    (re.compile(r"\b(?:DEC|FR|NFR|T|EV)-xx\b", re.IGNORECASE), "ID placeholder"),
    (re.compile(r"\bYYYY-MM-DD\b"), "unreplaced date placeholder"),
)
RESERVED_DOC_PATHS = set(REQUIRED_HEADINGS) | {
    "AGENTS.md",
    "docs/TESTING.md",
    "docs/NAVIGATION.md",
    "docs/DEPLOYMENT.md",
    "docs/EVIDENCE.md",
}


@dataclass(frozen=True)
class Issue:
    code: str
    path: str
    line: int
    message: str
    fix: str = ""

    def render(self) -> str:
        location = f"{self.path}:{self.line}" if self.line else self.path
        suffix = f" -> {self.fix}" if self.fix else ""
        return f"{self.code} {location}: {self.message}{suffix}"


@dataclass
class Heading:
    index: int
    level: int
    title: str


@dataclass
class Document:
    path: str
    text: str
    lines: list[str]
    headings: list[Heading] = field(default_factory=list)
    fenced: list[bool] = field(default_factory=list)


@dataclass
class Row:
    line: int
    cells: list[str]


@dataclass
class Table:
    line: int
    headers: list[str]
    rows: list[Row]

    def col(self, row: Row, name: str) -> str:
        return row.cells[self.headers.index(name)]


def add(issues: list[Issue], code: str, path: str, line: int, message: str, fix: str = "") -> None:
    issues.append(Issue(code, path, line, message, fix))


def parse_document(relpath: str, text: str, issues: list[Issue]) -> Document:
    lines = text.splitlines()
    doc = Document(relpath, text, lines, fenced=[False] * len(lines))
    fence_start: int | None = None
    fence_lang = ""

    for idx, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("```"):
            doc.fenced[idx] = True
            if fence_start is None:
                fence_start = idx
                fence_lang = stripped[3:].strip().split()[0].lower() if stripped[3:].strip() else ""
            else:
                fence_start = None
                fence_lang = ""
            continue

        if fence_start is not None:
            doc.fenced[idx] = True
            if fence_lang == "mermaid" and not stripped.startswith("%%"):
                for match in MERMAID_LABEL_RE.finditer(line):
                    label = match.group(1)
                    if any(ch in label for ch in "():"):
                        add(
                            issues,
                            "MERMAID-LABEL",
                            relpath,
                            idx + 1,
                            f'Mermaid node label [{label}] contains parentheses or a colon without quotes.',
                            'Wrap the label in double quotes, for example ["Step (1): start"].',
                        )
            continue

        match = HEADING_RE.match(line)
        if match:
            doc.headings.append(Heading(idx, len(match.group(1)), match.group(2).strip()))

    if fence_start is not None:
        add(
            issues,
            "FENCE-UNCLOSED",
            relpath,
            fence_start + 1,
            f"Unclosed code fence starting with language '{fence_lang or 'none'}'.",
            "Close the fence with ```.",
        )
    return doc


def norm_heading(title: str) -> str:
    return re.sub(r"\s+", " ", NUMBERED_HEADING_RE.sub("", title).strip().lower())


def section_bounds(doc: Document, title: str) -> tuple[int, int] | None:
    target = norm_heading(title)
    for heading in doc.headings:
        if heading.level != 2 or norm_heading(heading.title) != target:
            continue
        end = len(doc.lines)
        for nxt in doc.headings:
            if nxt.index > heading.index and nxt.level <= 2:
                end = nxt.index
                break
        return heading.index + 1, end
    return None


def check_headings(doc: Document, required: Iterable[str], issues: list[Issue]) -> None:
    h2s = [h for h in doc.headings if h.level == 2]
    positions: list[int] = []
    failed = False

    for wanted in required:
        target = norm_heading(wanted)
        hits = [h for h in h2s if norm_heading(h.title) == target]
        if not hits:
            add(issues, "HEADING-MISSING", doc.path, 0, f'Missing level-2 section "{wanted}".')
            failed = True
        elif len(hits) > 1:
            add(issues, "HEADING-DUP", doc.path, hits[1].index + 1, f'Duplicate section "{wanted}".')
            failed = True
        else:
            positions.append(hits[0].index)

    if not failed and positions != sorted(positions):
        add(
            issues,
            "HEADING-ORDER",
            doc.path,
            positions[0] + 1,
            "Required level-2 sections are not in the template order.",
        )


def require_section_content(doc: Document, sections: Iterable[str], issues: list[Issue]) -> None:
    for title in sections:
        bounds = section_bounds(doc, title)
        if bounds is None:
            continue
        start, end = bounds
        has_content = False
        for idx in range(start, end):
            stripped = doc.lines[idx].strip()
            if not stripped or HEADING_RE.match(stripped):
                continue
            has_content = True
            break
        if not has_content:
            add(
                issues,
                "SECTION-EMPTY",
                doc.path,
                start,
                f'Section "{title}" has no content after its heading.',
                "Write the required prose or table content from references/templates.md.",
            )


def split_table_row(line: str) -> list[str]:
    value = line.strip()
    if value.startswith("|"):
        value = value[1:]
    if value.endswith("|"):
        value = value[:-1]
    return [cell.replace("\\|", "|").strip() for cell in re.split(r"(?<!\\)\|", value)]


def is_table_line(line: str) -> bool:
    value = line.strip()
    return len(value) > 1 and value.startswith("|") and value.endswith("|")


def parse_table_block(
    doc: Document, block: list[tuple[int, str]], path: str, issues: list[Issue]
) -> Table | None:
    if len(block) < 2:
        add(issues, "TABLE-MALFORMED", path, block[0][0] + 1, "Table needs a header and separator row.")
        return None

    header_idx, header_line = block[0]
    headers = [cell.lower() for cell in split_table_row(header_line)]
    separator = split_table_row(block[1][1])
    if len(separator) != len(headers) or not all(TABLE_SEP_RE.fullmatch(cell) for cell in separator):
        add(
            issues,
            "TABLE-MALFORMED",
            path,
            block[1][0] + 1,
            "Table separator row is invalid or has a different column count than the header.",
            "Use a separator like | :--- | :--- |.",
        )
        return None

    rows: list[Row] = []
    for idx, raw in block[2:]:
        cells = split_table_row(raw)
        if len(cells) != len(headers):
            add(
                issues,
                "TABLE-MALFORMED",
                path,
                idx + 1,
                f"Table row has {len(cells)} cells; expected {len(headers)}.",
            )
            continue
        rows.append(Row(idx, cells))

    if not rows:
        add(issues, "TABLE-EMPTY", path, header_idx + 1, "Table has no data rows.")
    return Table(header_idx, headers, rows)


def section_tables(
    doc: Document, section: str, columns: Iterable[str], issues: list[Issue]
) -> list[Table]:
    bounds = section_bounds(doc, section)
    if bounds is None:
        return []
    start, end = bounds
    required = [column.lower() for column in columns]
    tables: list[Table] = []
    idx = start

    while idx < end:
        if doc.fenced[idx] or not is_table_line(doc.lines[idx]):
            idx += 1
            continue
        block: list[tuple[int, str]] = []
        while idx < end and not doc.fenced[idx] and is_table_line(doc.lines[idx]):
            block.append((idx, doc.lines[idx]))
            idx += 1
        table = parse_table_block(doc, block, doc.path, issues)
        if table and all(column in table.headers for column in required):
            tables.append(table)

    if not tables:
        add(
            issues,
            "TABLE-MISSING",
            doc.path,
            0,
            f'No table with columns {", ".join(columns)} found under section "{section}".',
            "Copy the matching table from references/templates.md.",
        )
    return tables


def parse_refs(cell: str) -> list[str]:
    return ID_RE.findall(cell)


def require_fields(table: Table, row: Row, columns: Iterable[str], path: str, issues: list[Issue]) -> None:
    for column in columns:
        if not table.col(row, column).strip():
            add(issues, "FIELD-EMPTY", path, row.line + 1, f"Column '{column}' is empty.")


def collect_decisions(doc: Document, issues: list[Issue]) -> dict[str, dict]:
    path = doc.path
    tables = section_tables(
        doc, "Glossary and Locked Decisions", ("id", "decision", "rationale", "requirements"), issues
    )
    records: dict[str, dict] = {}
    for table in tables:
        for row in table.rows:
            dec_id = table.col(row, "id")
            if not re.fullmatch(DEC_ROW, dec_id):
                add(issues, "ID-FORMAT", path, row.line + 1, f"Invalid decision ID '{dec_id}'.", "Use DEC-01 style IDs.")
                continue
            if dec_id in records:
                add(issues, "ID-DUP", path, row.line + 1, f"Duplicate decision ID {dec_id}.")
                continue
            require_fields(table, row, ("decision", "rationale", "requirements"), path, issues)
            decision_cell = table.col(row, "decision")
            requirements_cell = table.col(row, "requirements")
            refs = parse_refs(requirements_cell)
            none = NONE_RE.match(requirements_cell) is not None
            supersedes_match = SUPERSEDES_RE.search(decision_cell)
            records[dec_id] = {
                "line": row.line,
                "refs": refs,
                "none": none,
                "supersedes": supersedes_match.group(1) if supersedes_match else None,
            }

    for dec_id, record in records.items():
        supersedes = record["supersedes"]
        if not supersedes:
            continue
        if supersedes == dec_id:
            add(issues, "DEC-SELF-SUPERSEDE", path, record["line"] + 1, f"{dec_id} cannot supersede itself.")
        elif supersedes not in records:
            add(issues, "REF-UNKNOWN", path, record["line"] + 1, f"{dec_id} supersedes unknown {supersedes}.")
    return records


def validate_assumptions(doc: Document, issues: list[Issue]) -> int:
    path = doc.path
    tables = section_tables(
        doc,
        "Converted Structured Specification",
        ("id", "item", "kind", "resolution or revisit trigger"),
        issues,
    )
    seen: set[str] = set()
    count = 0
    for table in tables:
        for row in table.rows:
            count += 1
            row_id = table.col(row, "id").strip()
            if not re.fullmatch(r"AS-\d{2,}", row_id):
                add(issues, "ID-FORMAT", path, row.line + 1, f"Invalid assumption ID '{row_id}'.", "Use AS-01 style IDs.")
            elif row_id in seen:
                add(issues, "ID-DUP", path, row.line + 1, f"Duplicate assumption ID {row_id}.")
            else:
                seen.add(row_id)
            require_fields(table, row, ("item", "kind", "resolution or revisit trigger"), path, issues)
            kind = table.col(row, "kind").strip()
            if kind and kind not in ASSUMPTION_KINDS:
                add(
                    issues,
                    "ASSUMPTION-KIND",
                    path,
                    row.line + 1,
                    f"Invalid assumption kind '{kind}'.",
                    f"Use one of: {', '.join(ASSUMPTION_KINDS)}.",
                )
    return count


def collect_requirements(
    doc: Document, section: str, prefix: str, detail_column: str, issues: list[Issue]
) -> dict[str, dict]:
    path = doc.path
    tables = section_tables(doc, section, ("id", "requirement", detail_column, "decisions"), issues)
    records: dict[str, dict] = {}
    id_pattern = re.compile(rf"^{prefix}-\d{{2,}}$")
    for table in tables:
        for row in table.rows:
            req_id = table.col(row, "id")
            if not id_pattern.fullmatch(req_id):
                add(issues, "ID-FORMAT", path, row.line + 1, f"Invalid requirement ID '{req_id}'.", f"Use {prefix}-01 style IDs.")
                continue
            if req_id in records:
                add(issues, "ID-DUP", path, row.line + 1, f"Duplicate requirement ID {req_id}.")
                continue
            require_fields(table, row, ("requirement", detail_column, "decisions"), path, issues)
            refs = parse_refs(table.col(row, "decisions"))
            if not refs:
                add(issues, "REQ-NO-DEC", path, row.line + 1, f"{req_id} has no DEC reference.", "Add at least one DEC-id to the Decisions cell.")
            records[req_id] = {
                "line": row.line,
                "path": path,
                "decs": refs,
            }
    return records


def validate_dec_links(decs: dict[str, dict], reqs: dict[str, dict], path: str, issues: list[Issue]) -> None:
    for req_id, req in reqs.items():
        for ref in req["decs"]:
            if not ref.startswith("DEC-"):
                add(issues, "REF-WRONG-TYPE", req["path"], req["line"] + 1, f"{req_id} Decisions cell contains non-DEC reference {ref}.")
            elif ref not in decs:
                add(issues, "REF-UNKNOWN", req["path"], req["line"] + 1, f"{req_id} references unknown {ref}.")
            elif decs[ref]["none"]:
                add(
                    issues,
                    "DEC-LINK-NONE",
                    req["path"],
                    req["line"] + 1,
                    f"{req_id} references {ref}, but {ref} says it has no requirement impact.",
                )
            elif req_id not in decs[ref]["refs"]:
                add(
                    issues,
                    "DEC-LINK-ASYMMETRIC",
                    req["path"],
                    req["line"] + 1,
                    f"{req_id} references {ref}, but {ref} does not list {req_id}.",
                    f"Add {req_id} to the Requirements cell for {ref}.",
                )

    for dec_id, record in decs.items():
        if record["none"]:
            if record["refs"]:
                add(issues, "DEC-LINK-CONFLICT", path, record["line"] + 1, f"{dec_id} lists both 'none' and requirement IDs.")
            continue
        if not record["refs"]:
            add(
                issues,
                "DEC-NO-LINK",
                path,
                record["line"] + 1,
                f"{dec_id} lists no requirement IDs and does not start with 'none'.",
                "List its FR/NFR IDs or write 'none - <reason>'.",
            )
            continue
        for ref in record["refs"]:
            if ref not in reqs:
                add(issues, "REF-UNKNOWN", path, record["line"] + 1, f"{dec_id} references unknown requirement {ref}.")
            elif dec_id not in reqs[ref]["decs"]:
                add(
                    issues,
                    "DEC-LINK-ASYMMETRIC",
                    path,
                    record["line"] + 1,
                    f"{dec_id} lists {ref}, but {ref} does not reference {dec_id}.",
                    f"Add {dec_id} to the Decisions cell for {ref}.",
                )


def validate_dec_ref_types(decs: dict[str, dict], path: str, issues: list[Issue]) -> None:
    for dec_id, record in decs.items():
        for ref in record["refs"]:
            if not ref.startswith(("FR-", "NFR-")):
                add(
                    issues,
                    "REF-WRONG-TYPE",
                    path,
                    record["line"] + 1,
                    f"{dec_id} Requirements cell contains unsupported reference {ref}.",
                    "Use only FR-xx or NFR-xx IDs, or 'none - <reason>'.",
                )


def _validated_task_dependencies(tasks: dict[str, dict], issues: list[Issue]) -> None:
    path = "docs/PLAN.md"
    for task_id, task in tasks.items():
        valid_deps: list[str] = []
        for dep in task["deps"]:
            if dep == task_id:
                add(issues, "TASK-SELF-DEP", path, task["line"] + 1, f"{task_id} depends on itself.")
            elif dep not in tasks:
                add(issues, "REF-UNKNOWN", path, task["line"] + 1, f"{task_id} depends on unknown task {dep}.")
            else:
                valid_deps.append(dep)
                if task["status"] in ("In progress", "Done") and tasks[dep]["status"] != "Done":
                    add(
                        issues,
                        "TASK-DEP-STATUS",
                        path,
                        task["line"] + 1,
                        f"{task_id} is '{task['status']}' but dependency {dep} is '{tasks[dep]['status']}'.",
                        f"Set {dep} to Done first, or keep {task_id} Not started or Blocked.",
                    )

    visiting: set[str] = set()
    visited: set[str] = set()
    reported: set[str] = set()

    def visit(task_id: str) -> None:
        if task_id in visited:
            return
        if task_id in visiting:
            if task_id not in reported:
                reported.add(task_id)
                add(
                    issues,
                    "TASK-DEP-CYCLE",
                    path,
                    tasks[task_id]["line"] + 1,
                    f"Dependency cycle detected involving {task_id}.",
                    "Remove or reverse one dependency in the cycle.",
                )
            return
        visiting.add(task_id)
        for dep in tasks[task_id]["deps"]:
            if dep in tasks:
                visit(dep)
        visiting.remove(task_id)
        visited.add(task_id)

    for task_id in tasks:
        visit(task_id)


def collect_tasks(doc: Document, reqs: dict[str, dict], issues: list[Issue]) -> dict[str, dict]:
    path = doc.path
    tables = section_tables(
        doc, "Tasks", ("task", "requirements", "status", "depends on", "files", "verification"), issues
    )
    tasks: dict[str, dict] = {}
    for table in tables:
        for row in table.rows:
            task_id = table.col(row, "task")
            if not re.fullmatch(r"T-\d{2,}", task_id):
                add(issues, "ID-FORMAT", path, row.line + 1, f"Invalid task ID '{task_id}'.", "Use T-01 style IDs.")
                continue
            if task_id in tasks:
                add(issues, "ID-DUP", path, row.line + 1, f"Duplicate task ID {task_id}.")
                continue
            require_fields(
                table, row, ("requirements", "status", "depends on", "files", "verification"), path, issues
            )
            status = table.col(row, "status").strip()
            if status and status not in TASK_STATUSES:
                add(
                    issues,
                    "TASK-STATUS",
                    path,
                    row.line + 1,
                    f"Invalid task status '{status}'.",
                    f"Use one of: {', '.join(TASK_STATUSES)}.",
                )
            refs = parse_refs(table.col(row, "requirements"))
            if not refs:
                add(issues, "TASK-NO-REQ", path, row.line + 1, f"{task_id} references no FR/NFR.")
            linked: list[str] = []
            for ref in refs:
                if not ref.startswith(("FR-", "NFR-")):
                    add(issues, "REF-WRONG-TYPE", path, row.line + 1, f"{task_id} Requirements cell contains unsupported reference {ref}.")
                elif ref not in reqs:
                    add(issues, "REF-UNKNOWN", path, row.line + 1, f"{task_id} references unknown requirement {ref}.")
                else:
                    linked.append(ref)

            depends_cell = table.col(row, "depends on").strip()
            depends_none = NONE_RE.match(depends_cell) is not None
            deps = [] if depends_none else parse_refs(depends_cell)
            if depends_cell and not depends_none and not deps:
                add(
                    issues,
                    "TASK-DEP-FORMAT",
                    path,
                    row.line + 1,
                    f"{task_id} Depends on cell lists no T-xx ID and does not start with 'none'.",
                    "Use T-01 style IDs or 'none - <reason>'.",
                )
            for dep in deps:
                if not dep.startswith("T-"):
                    add(
                        issues,
                        "REF-WRONG-TYPE",
                        path,
                        row.line + 1,
                        f"{task_id} Depends on cell contains non-task reference {dep}.",
                    )
            valid_deps = [dep for dep in deps if dep.startswith("T-")]
            tasks[task_id] = {
                "line": row.line,
                "refs": set(linked),
                "status": status,
                "deps": valid_deps,
            }

    _validated_task_dependencies(tasks, issues)

    covered = {ref for task in tasks.values() for ref in task["refs"]}
    for req_id, req in reqs.items():
        if req_id not in covered:
            add(
                issues,
                "COVER-TASK",
                req["path"],
                req["line"] + 1,
                f"{req_id} is not covered by any task in docs/PLAN.md.",
                "Add the requirement ID to at least one Tasks row.",
            )
    return tasks


def collect_evidence(
    doc: Document, reqs: dict[str, dict], tasks: dict[str, dict], issues: list[Issue]
) -> dict[str, dict]:
    path = doc.path
    tables = section_tables(
        doc,
        "Verification Results",
        ("id", "requirement", "task", "command", "observed result", "result", "reported at"),
        issues,
    )
    records: dict[str, dict] = {}
    for table in tables:
        for row in table.rows:
            ev_id = table.col(row, "id").strip()
            if not re.fullmatch(r"EV-\d{2,}", ev_id):
                add(issues, "ID-FORMAT", path, row.line + 1, f"Invalid evidence ID '{ev_id}'.", "Use EV-01 style IDs.")
                continue
            if ev_id in records:
                add(issues, "ID-DUP", path, row.line + 1, f"Duplicate evidence ID {ev_id}.")
                continue
            require_fields(
                table,
                row,
                ("requirement", "task", "command", "observed result", "result", "reported at"),
                path,
                issues,
            )
            req_refs = parse_refs(table.col(row, "requirement"))
            if not req_refs:
                add(issues, "EVIDENCE-NO-REQ", path, row.line + 1, f"{ev_id} references no FR/NFR.")
            valid_reqs: list[str] = []
            for ref in req_refs:
                if not ref.startswith(("FR-", "NFR-")):
                    add(issues, "REF-WRONG-TYPE", path, row.line + 1, f"{ev_id} Requirement cell contains unsupported reference {ref}.")
                elif ref not in reqs:
                    add(issues, "REF-UNKNOWN", path, row.line + 1, f"{ev_id} references unknown requirement {ref}.")
                else:
                    valid_reqs.append(ref)

            task_refs = parse_refs(table.col(row, "task"))
            if not task_refs:
                add(issues, "EVIDENCE-NO-TASK", path, row.line + 1, f"{ev_id} references no task.")
            valid_tasks: list[str] = []
            for ref in task_refs:
                if not ref.startswith("T-"):
                    add(issues, "REF-WRONG-TYPE", path, row.line + 1, f"{ev_id} Task cell contains non-task reference {ref}.")
                elif ref not in tasks:
                    add(issues, "REF-UNKNOWN", path, row.line + 1, f"{ev_id} references unknown task {ref}.")
                else:
                    valid_tasks.append(ref)
            for task_id in valid_tasks:
                for req_id in valid_reqs:
                    if req_id not in tasks[task_id]["refs"]:
                        add(
                            issues,
                            "EVIDENCE-TASK-MISMATCH",
                            path,
                            row.line + 1,
                            f"{ev_id} links {req_id} to {task_id}, but {task_id} does not list {req_id}.",
                        )

            result = table.col(row, "result").strip()
            if result and result not in EVIDENCE_RESULTS:
                add(
                    issues,
                    "EVIDENCE-RESULT",
                    path,
                    row.line + 1,
                    f"Invalid evidence result '{result}'.",
                    f"Use one of: {', '.join(EVIDENCE_RESULTS)}.",
                )
            reported_at = table.col(row, "reported at").strip()
            if reported_at and not TIMESTAMP_RE.fullmatch(reported_at):
                add(
                    issues,
                    "EVIDENCE-TIMESTAMP",
                    path,
                    row.line + 1,
                    f"Evidence timestamp '{reported_at}' must be YYYY-MM-DD HH:MM.",
                )
            records[ev_id] = {
                "line": row.line,
                "reqs": set(valid_reqs),
                "tasks": set(valid_tasks),
                "result": result,
            }
    return records


def collect_tests(doc: Document, reqs: dict[str, dict], issues: list[Issue]) -> int:
    path = doc.path
    tables = section_tables(doc, "Test Mapping", ("requirement", "test", "type"), issues)
    covered: set[str] = set()
    row_count = 0
    for table in tables:
        for row in table.rows:
            row_count += 1
            refs = parse_refs(table.col(row, "requirement"))
            test_cell = table.col(row, "test").strip()
            type_cell = table.col(row, "type").strip()
            require_fields(table, row, ("requirement", "test", "type"), path, issues)
            if not refs:
                add(issues, "TEST-NO-REQ", path, row.line + 1, "Test row references no FR/NFR.")
            valid: list[str] = []
            for ref in refs:
                if not ref.startswith(("FR-", "NFR-")):
                    add(issues, "REF-WRONG-TYPE", path, row.line + 1, f"Test row contains unsupported reference {ref}.")
                elif ref not in reqs:
                    add(issues, "REF-UNKNOWN", path, row.line + 1, f"Test row references unknown requirement {ref}.")
                else:
                    valid.append(ref)
            if test_cell and type_cell:
                covered.update(valid)

    for req_id, req in reqs.items():
        if req_id not in covered:
            add(
                issues,
                "COVER-TEST",
                req["path"],
                req["line"] + 1,
                f"{req_id} is not covered by any test row in docs/PLAN.md.",
                "Add a Test Mapping row with an existing FR/NFR, test name or path, and type.",
            )
    return row_count


def validate_alternatives(plan_doc: Document, issues: list[Issue]) -> None:
    tables = section_tables(
        plan_doc, "Alternatives and Risks", ("option or risk", "assessment", "decision or mitigation"), issues
    )
    for table in tables:
        for row in table.rows:
            require_fields(
                table, row, ("option or risk", "assessment", "decision or mitigation"), plan_doc.path, issues
            )


def validate_contracts(plan_doc: Document, issues: list[Issue]) -> None:
    if section_bounds(plan_doc, "Contracts and Data Model") is None:
        return
    tables = section_tables(
        plan_doc, "Contracts and Data Model", ("contract", "change", "compatibility", "coverage"), issues
    )
    for table in tables:
        for row in table.rows:
            require_fields(
                table, row, ("contract", "change", "compatibility", "coverage"), plan_doc.path, issues
            )


def validate_testing(doc: Document, issues: list[Issue]) -> None:
    tables = section_tables(doc, "Regression Groups", ("change area", "required suites"), issues)
    for table in tables:
        for row in table.rows:
            require_fields(table, row, ("change area", "required suites"), doc.path, issues)


def validate_navigation(doc: Document, issues: list[Issue]) -> None:
    routes = section_tables(doc, "Routes", ("route", "screen", "guard"), issues)
    for table in routes:
        for row in table.rows:
            require_fields(table, row, ("route", "screen", "guard"), doc.path, issues)
    coupling = section_tables(
        doc,
        "Shared Component Coupling",
        ("shared component", "used by", "state source", "regression suite"),
        issues,
    )
    for table in coupling:
        for row in table.rows:
            require_fields(
                table, row, ("shared component", "used by", "state source", "regression suite"), doc.path, issues
            )


def validate_phase_gates(doc: Document, evidence: dict[str, dict], issues: list[Issue]) -> None:
    path = doc.path
    tables = section_tables(doc, "Phase Gates", ("phase", "exit criteria", "status", "evidence"), issues)
    row_count = 0
    for table in tables:
        for row in table.rows:
            row_count += 1
            require_fields(table, row, ("phase", "exit criteria", "status", "evidence"), path, issues)
            status = table.col(row, "status").strip()
            if status and status not in PHASE_STATUSES:
                add(
                    issues,
                    "PHASE-STATUS",
                    path,
                    row.line + 1,
                    f"Invalid phase gate status '{status}'.",
                    f"Use one of: {', '.join(PHASE_STATUSES)}.",
                )
            evidence_cell = table.col(row, "evidence").strip()
            none = NONE_RE.match(evidence_cell) is not None
            refs = parse_refs(evidence_cell)
            valid_evidence: list[str] = []
            for ref in refs:
                if not ref.startswith("EV-"):
                    add(issues, "REF-WRONG-TYPE", path, row.line + 1, f"Phase gate Evidence cell contains non-evidence reference {ref}.")
                elif ref not in evidence:
                    add(issues, "REF-UNKNOWN", path, row.line + 1, f"Phase gate references unknown evidence {ref}.")
                else:
                    valid_evidence.append(ref)
            if evidence_cell and not none and not refs:
                add(
                    issues,
                    "PHASE-EVIDENCE-FORMAT",
                    path,
                    row.line + 1,
                    "Evidence cell lists no EV-xx ID and does not start with 'none'.",
                    "Use EV-01 style IDs or 'none - <reason>'.",
                )
            if status in ("Pass", "Fail"):
                if none or not valid_evidence:
                    add(
                        issues,
                        "PHASE-EVIDENCE-MISSING",
                        path,
                        row.line + 1,
                        f"Phase gate marked {status} must reference at least one existing EV-xx row.",
                        "Add evidence to docs/EVIDENCE.md and reference its EV IDs here.",
                    )
                elif status == "Pass" and any(evidence[ref]["result"] != "Pass" for ref in valid_evidence):
                    add(
                        issues,
                        "PHASE-EVIDENCE-RESULT",
                        path,
                        row.line + 1,
                        "A Pass phase gate may reference only evidence rows with result Pass.",
                    )
                elif status == "Fail" and not any(evidence[ref]["result"] == "Fail" for ref in valid_evidence):
                    add(
                        issues,
                        "PHASE-EVIDENCE-RESULT",
                        path,
                        row.line + 1,
                        "A Fail phase gate must reference at least one evidence row with result Fail.",
                    )
    if tables and row_count != 4:
        add(
            issues,
            "PHASE-ROW-COUNT",
            path,
            0,
            f"Phase Gates has {row_count} rows; expected exactly 4.",
            "Use the four phase rows from references/templates.md.",
        )


def validate_change_log(doc: Document, decs: dict[str, dict], issues: list[Issue]) -> int:
    path = doc.path
    tables = section_tables(doc, "Change Log", ("entry", "timestamp", "change", "decision"), issues)
    entries: set[str] = set()
    count = 0
    for table in tables:
        for row in table.rows:
            count += 1
            entry = table.col(row, "entry")
            if not re.fullmatch(r"LOG-\d{2,}", entry):
                add(issues, "ID-FORMAT", path, row.line + 1, f"Invalid change-log ID '{entry}'.", "Use LOG-01 style IDs.")
            elif entry in entries:
                add(issues, "ID-DUP", path, row.line + 1, f"Duplicate change-log ID {entry}.")
            else:
                entries.add(entry)
            require_fields(table, row, ("timestamp", "change", "decision"), path, issues)
            timestamp = table.col(row, "timestamp").strip()
            if timestamp and not TIMESTAMP_RE.fullmatch(timestamp):
                add(
                    issues,
                    "LOG-TIMESTAMP",
                    path,
                    row.line + 1,
                    f"Change-log timestamp '{timestamp}' must be YYYY-MM-DD HH:MM.",
                )
            decision_cell = table.col(row, "decision")
            refs = parse_refs(decision_cell)
            if decision_cell.strip() and not refs:
                add(
                    issues,
                    "LOG-NO-DEC",
                    path,
                    row.line + 1,
                    f"{entry} Decision cell references no DEC-xx ID.",
                    "Add the governing DEC-xx IDs.",
                )
            for ref in refs:
                if not ref.startswith("DEC-"):
                    add(issues, "REF-WRONG-TYPE", path, row.line + 1, f"{entry} Decision cell contains non-DEC reference {ref}.")
                elif ref not in decs:
                    add(issues, "REF-UNKNOWN", path, row.line + 1, f"{entry} references unknown decision {ref}.")
    if count == 0:
        add(issues, "LOG-EMPTY", path, 0, "Change Log has no entries.", "Add at least the initial LOG-01 row.")
    return count


def scan_placeholders(doc: Document, issues: list[Issue], exclude: tuple[int, int] | None = None) -> None:
    start, end = exclude if exclude else (-1, -1)
    for idx, line in enumerate(doc.lines):
        if start <= idx < end or doc.fenced[idx]:
            continue
        scan_line = INLINE_CODE_RE.sub("", line)
        for pattern, label in PLACEHOLDER_PATTERNS:
            for match in pattern.finditer(scan_line):
                add(
                    issues,
                    "PLACEHOLDER",
                    doc.path,
                    idx + 1,
                    f"Unresolved {label}: '{match.group(0).strip()}'.",
                    "Replace it with a concrete value before validation.",
                )


def validate_agents(doc: Document, issues: list[Issue], line_limit: int = AGENTS_LINE_LIMIT) -> None:
    if len(doc.lines) > line_limit:
        add(
            issues,
            "AGENT-BUDGET",
            doc.path,
            1,
            f"AGENTS.md has {len(doc.lines)} lines; limit is {line_limit}.",
            "Remove duplicated instructions and keep only routing, rules, and verify commands.",
        )
    bounds = section_bounds(doc, "Source of Truth")
    if bounds is None:
        add(
            issues,
            "AGENT-ROUTE",
            doc.path,
            0,
            'AGENTS.md has no "Source of Truth" section.',
            "Add a level-2 Source of Truth section that routes to the core docs.",
        )
        return
    start, end = bounds
    bullets = [doc.lines[idx].lower() for idx in range(start, end) if re.match(r"^\s*[-*]\s+", doc.lines[idx])]
    for target in ("docs/spec.md", "docs/plan.md", "docs/decisions.md"):
        if not any(target in bullet for bullet in bullets):
            add(
                issues,
                "AGENT-ROUTE",
                doc.path,
                start,
                f"AGENTS.md Source of Truth has no bullet routing to {target}.",
                "Add a Source of Truth bullet for it.",
            )


def load_config(root: Path, issues: list[Issue]) -> dict:
    config: dict = {"agents_line_limit": AGENTS_LINE_LIMIT, "extra_docs": []}
    path = root / ".arc-specs.json"
    if not path.is_file():
        return config

    def config_error(message: str, fix: str = "") -> None:
        add(issues, "CONFIG-INVALID", ".arc-specs.json", 0, message, fix)

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        config_error(f"Could not read config as JSON: {exc}")
        return config
    if not isinstance(raw, dict):
        config_error("Config must be a JSON object.")
        return config

    allowed_keys = {"agents_line_limit", "extra_docs"}
    for key in sorted(set(raw) - allowed_keys):
        config_error(f"Unknown config key '{key}'.", f"Allowed keys: {', '.join(sorted(allowed_keys))}.")

    limit = raw.get("agents_line_limit", AGENTS_LINE_LIMIT)
    if isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0:
        config_error("agents_line_limit must be a positive integer.")
    else:
        config["agents_line_limit"] = limit

    extra = raw.get("extra_docs", [])
    if not isinstance(extra, list):
        config_error("extra_docs must be a list.")
        extra = []
    seen: set[str] = set()
    for index, entry in enumerate(extra):
        label = f"extra_docs[{index}]"
        if not isinstance(entry, dict):
            config_error(f"{label} must be an object.")
            continue
        raw_path = entry.get("path")
        if not isinstance(raw_path, str) or not raw_path.strip():
            config_error(f"{label}.path must be a non-empty relative path.")
            continue
        normalized = raw_path.replace("\\", "/")
        pure = PurePosixPath(normalized)
        if pure.is_absolute() or ".." in pure.parts or str(pure) in ("", ".") or ":" in normalized:
            config_error(f"{label}.path must stay inside the project root: {raw_path}")
            continue
        rel = str(pure)
        target = (root / rel).resolve()
        try:
            target.relative_to(root.resolve())
        except ValueError:
            config_error(f"{label}.path must stay inside the project root: {raw_path}")
            continue
        if rel in RESERVED_DOC_PATHS:
            config_error(f"{label}.path collides with a built-in Arc Specs document: {rel}")
            continue
        if rel in seen:
            config_error(f"{label}.path is duplicated: {rel}")
            continue

        headings = entry.get("headings", [])
        if not isinstance(headings, list) or not all(isinstance(h, str) and h.strip() for h in headings):
            config_error(f"{label}.headings must be a list of non-empty strings.")
            continue
        profiles = entry.get("profiles", ["standard", "full"])
        if (
            not isinstance(profiles, list)
            or not profiles
            or not all(isinstance(p, str) and p in ("standard", "full") for p in profiles)
        ):
            config_error(f"{label}.profiles must contain only 'standard' and/or 'full'.")
            continue
        seen.add(rel)
        config["extra_docs"].append(
            {
                "path": rel,
                "headings": [h.strip() for h in headings],
                "profiles": set(profiles),
            }
        )
    return config


def _load(root: Path, relpath: str, issues: list[Issue]) -> Document | None:
    full = root / relpath
    try:
        text = full.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        add(issues, "FILE-READ", relpath, 0, f"Could not read file as UTF-8: {exc}")
        return None
    if not text.strip():
        add(issues, "EMPTY-FILE", relpath, 0, "File is empty.")
        return None
    return parse_document(relpath, text, issues)


def validate_repo(
    root: Path,
    profile: str = "standard",
    ui: bool = False,
    deploy: bool = False,
    evidence: bool = False,
) -> list[Issue]:
    if profile not in PROFILES:
        raise ValueError(f"Unknown profile: {profile}")
    issues: list[Issue] = []
    if profile == "quick":
        return issues

    config = load_config(root, issues)
    required = ["docs/DECISIONS.md", "docs/SPEC.md", "docs/PLAN.md"]
    if profile == "full":
        required.append("docs/TESTING.md")
    if ui:
        required.append("docs/NAVIGATION.md")
    if deploy:
        required.append("docs/DEPLOYMENT.md")
    if evidence:
        required.append("docs/EVIDENCE.md")

    extra_headings: dict[str, tuple[str, ...]] = {}
    for extra in config["extra_docs"]:
        if profile not in extra["profiles"]:
            continue
        required.append(extra["path"])
        if extra["headings"]:
            extra_headings[extra["path"]] = tuple(extra["headings"])

    docs: dict[str, Document] = {}
    missing = False
    for relpath in required:
        full = root / relpath
        if not full.is_file():
            add(issues, "MISSING-FILE", relpath, 0, "Required file is missing.")
            missing = True
            continue
        doc = _load(root, relpath, issues)
        if doc is None:
            missing = True
        else:
            docs[relpath] = doc
    if missing:
        return issues

    optional = ["AGENTS.md", "docs/TESTING.md", "docs/NAVIGATION.md", "docs/DEPLOYMENT.md", "docs/EVIDENCE.md"]
    for relpath in optional:
        if relpath in docs or not (root / relpath).is_file():
            continue
        doc = _load(root, relpath, issues)
        if doc is not None:
            docs[relpath] = doc

    for relpath, doc in docs.items():
        exclude = None
        if relpath == "docs/DECISIONS.md":
            exclude = section_bounds(doc, "Original Raw Prompt")
        scan_placeholders(doc, issues, exclude)
        headings = REQUIRED_HEADINGS.get(relpath)
        if relpath == "docs/PLAN.md" and profile == "full" and headings is not None:
            headings = headings + ("Phase Gates",)
        if relpath in extra_headings:
            headings = extra_headings[relpath]
        if headings is not None:
            check_headings(doc, headings, issues)
        prose = PROSE_SECTIONS.get(relpath)
        if prose:
            require_section_content(doc, prose, issues)

    agents_doc = docs.get("AGENTS.md")
    if agents_doc is not None:
        validate_agents(agents_doc, issues, config["agents_line_limit"])

    decisions_doc = docs["docs/DECISIONS.md"]
    spec_doc = docs["docs/SPEC.md"]
    plan_doc = docs["docs/PLAN.md"]

    decs = collect_decisions(decisions_doc, issues)
    frs = collect_requirements(spec_doc, "Functional Requirements", "FR", "acceptance criterion", issues)
    nfrs = collect_requirements(spec_doc, "Non-Functional and Negative Requirements", "NFR", "verification", issues)
    reqs = {**frs, **nfrs}

    validate_assumptions(decisions_doc, issues)
    validate_dec_ref_types(decs, decisions_doc.path, issues)
    validate_dec_links(decs, reqs, decisions_doc.path, issues)
    tasks = collect_tasks(plan_doc, reqs, issues)
    evidence_records: dict[str, dict] = {}
    evidence_doc = docs.get("docs/EVIDENCE.md")
    if evidence_doc is not None:
        evidence_records = collect_evidence(evidence_doc, reqs, tasks, issues)
    collect_tests(plan_doc, reqs, issues)
    validate_alternatives(plan_doc, issues)
    validate_contracts(plan_doc, issues)
    testing_doc = docs.get("docs/TESTING.md")
    if testing_doc is not None:
        validate_testing(testing_doc, issues)
    navigation_doc = docs.get("docs/NAVIGATION.md")
    if navigation_doc is not None:
        validate_navigation(navigation_doc, issues)
    if profile == "full":
        validate_phase_gates(plan_doc, evidence_records, issues)
    validate_change_log(decisions_doc, decs, issues)
    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate an Arc Specs documentation suite.")
    parser.add_argument("--root", default=".", help="Project root directory (default: current directory).")
    parser.add_argument("--profile", choices=PROFILES, default="standard", help="Arc Specs profile (default: standard).")
    parser.add_argument("--ui", action="store_true", help="Require docs/NAVIGATION.md (UI projects).")
    parser.add_argument("--deploy", action="store_true", help="Require docs/DEPLOYMENT.md.")
    parser.add_argument("--evidence", action="store_true", help="Require docs/EVIDENCE.md (converge checks).")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"ERROR: Project root not found or not a directory: {root}", file=sys.stderr)
        return 2

    issues = validate_repo(root, args.profile, args.ui, args.deploy, args.evidence)
    if issues:
        print(f"ARC-SPECS VERIFICATION FAILED ({len(issues)} issues, profile={args.profile}):", file=sys.stderr)
        for issue in issues:
            print(f"  - {issue.render()}", file=sys.stderr)
        return 1

    if args.profile == "quick":
        print("ARC-SPECS VERIFICATION PASSED (quick profile requires no artifacts).")
    else:
        print(f"ARC-SPECS VERIFICATION PASSED (0 issues, profile={args.profile}, root={root}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
