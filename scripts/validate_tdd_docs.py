#!/usr/bin/env python3
"""Validate concise documentation produced by tdd-skill."""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable


WORK_ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
STEP_ID_RE = re.compile(r"^\d{3}$")
PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
TASK_LIST_RE = re.compile(r"(?m)^\s*[-*]\s+\[[ xX]\]")
STATUS_LINE_RE = re.compile(
    r"(?mi)^\s*(?:[-*]\s*)?(?:work\s+|step\s+)?status\s*:"
)

PLAN_MARKERS = (
    "goal",
    "non-goals",
    "acceptance",
    "constraints",
    "dependencies",
    "steps",
)
STEP_MARKERS_BY_MODE = {
    "behavior": (
        "outcome",
        "behavior",
        "files",
        "red",
        "green",
        "refactor",
        "verify",
        "done",
    ),
    "refactor": (
        "outcome",
        "behavior",
        "files",
        "baseline",
        "changes",
        "verify",
        "done",
    ),
    "exempt": ("outcome", "files", "exemption", "changes", "verify", "done"),
}
PROGRESS_MARKERS = (
    "current",
    "evidence",
    "next",
    "blockers",
    "decisions",
    "history",
)

STEP_MODES = {"behavior", "refactor", "exempt"}
WORK_STATUSES = {"active", "blocked", "done"}
STEP_STATUSES = {
    "pending",
    "in_progress",
    "red_verified",
    "green_verified",
    "blocked",
    "done",
}
EMPTY_EVIDENCE = {"", "pending", "n/a", "none", "not run", "not required"}


def _relative(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def _read(path: Path, root: Path, errors: list[str]) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        errors.append(f"{_relative(path, root)}: cannot read UTF-8 Markdown: {exc}")
        return None


def _marker(name: str) -> str:
    return f"<!-- tdd-skill:{name} -->"


def _require_markers(
    path: Path,
    text: str,
    names: Iterable[str],
    root: Path,
    errors: list[str],
) -> None:
    for name in names:
        if _marker(name) not in text:
            errors.append(f"{_relative(path, root)}: missing tdd-skill:{name} marker")


def _parse_control_block(text: str, name: str) -> dict[str, str] | None:
    pattern = re.compile(
        rf"<!--\s*tdd-skill:{re.escape(name)}\s*\n(.*?)\n-->",
        re.DOTALL,
    )
    match = pattern.search(text)
    if match is None:
        return None

    fields: dict[str, str] = {}
    for raw_line in match.group(1).splitlines():
        line = raw_line.strip()
        if not line or ":" not in line:
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip().strip("`")
    return fields


def _section(text: str, marker_name: str) -> str:
    start_marker = _marker(marker_name)
    start = text.find(start_marker)
    if start < 0:
        return ""
    start += len(start_marker)
    next_marker = text.find("<!-- tdd-skill:", start)
    return text[start:] if next_marker < 0 else text[start:next_marker]


def _bullet_field(section: str, label: str) -> str | None:
    match = re.search(
        rf"(?mi)^\s*[-*]\s+{re.escape(label)}:\s*(.*?)\s*$",
        section,
    )
    if match is None:
        return None
    return match.group(1).strip().strip("`")


def _has_evidence(value: str | None) -> bool:
    return value is not None and value.strip().lower() not in EMPTY_EVIDENCE


def _check_no_dynamic_status(
    path: Path, text: str, root: Path, errors: list[str]
) -> None:
    if TASK_LIST_RE.search(text):
        errors.append(
            f"{_relative(path, root)}: task-list checkbox duplicates progress status"
        )
    if STATUS_LINE_RE.search(text):
        errors.append(
            f"{_relative(path, root)}: status belongs only in progress.md"
        )


def _check_placeholders(path: Path, text: str, root: Path, errors: list[str]) -> None:
    placeholders = sorted(set(PLACEHOLDER_RE.findall(text)))
    if placeholders:
        errors.append(
            f"{_relative(path, root)}: replace template placeholders: "
            + ", ".join(placeholders)
        )


def _validate_step_file(
    path: Path, root: Path, errors: list[str]
) -> tuple[str, str] | None:
    text = _read(path, root, errors)
    if text is None:
        return None

    _check_no_dynamic_status(path, text, root, errors)
    _check_placeholders(path, text, root, errors)

    control = _parse_control_block(text, "step")
    if control is None:
        errors.append(f"{_relative(path, root)}: missing tdd-skill:step control block")
        return None

    step_id = control.get("id", "")
    mode = control.get("mode", "")
    if not STEP_ID_RE.fullmatch(step_id):
        errors.append(f"{_relative(path, root)}: step id must use three digits")
    if not path.name.startswith(f"{step_id}-"):
        errors.append(
            f"{_relative(path, root)}: filename must start with step id {step_id}-"
        )
    if mode not in STEP_MODES:
        errors.append(
            f"{_relative(path, root)}: mode must be behavior, refactor, or exempt"
        )
    if not STEP_ID_RE.fullmatch(step_id) or mode not in STEP_MODES:
        return None
    _require_markers(path, text, STEP_MARKERS_BY_MODE[mode], root, errors)
    return step_id, mode


def _require_evidence(
    work_dir: Path,
    label: str,
    evidence: dict[str, str | None],
    root: Path,
    errors: list[str],
    message: str | None = None,
) -> None:
    if not _has_evidence(evidence.get(label)):
        detail = message or f"{label} evidence is required"
        errors.append(f"{_relative(work_dir / 'progress.md', root)}: {detail}")


def _validate_current_evidence(
    work_dir: Path,
    mode: str,
    step_status: str,
    evidence: dict[str, str | None],
    root: Path,
    errors: list[str],
) -> None:
    if step_status in {"pending", "in_progress", "blocked"}:
        return

    if mode == "behavior":
        _require_evidence(work_dir, "Baseline", evidence, root, errors)
        if step_status in {"red_verified", "green_verified", "done"}:
            _require_evidence(work_dir, "RED", evidence, root, errors)
        if step_status in {"green_verified", "done"}:
            _require_evidence(work_dir, "GREEN", evidence, root, errors)
        if step_status == "done":
            _require_evidence(work_dir, "VERIFY", evidence, root, errors)
        return

    if step_status in {"red_verified", "green_verified"}:
        errors.append(
            f"{_relative(work_dir / 'progress.md', root)}: "
            f"{mode} mode cannot use {step_status}"
        )
        return

    if step_status == "done" and mode == "refactor":
        _require_evidence(work_dir, "Baseline", evidence, root, errors)
        _require_evidence(work_dir, "VERIFY", evidence, root, errors)
    elif step_status == "done" and mode == "exempt":
        _require_evidence(
            work_dir,
            "Exemption",
            evidence,
            root,
            errors,
            "explicit exemption reason is required",
        )
        _require_evidence(work_dir, "VERIFY", evidence, root, errors)


def _validate_work_item(work_dir: Path, root: Path) -> list[str]:
    errors: list[str] = []
    work_id = work_dir.name
    if not WORK_ID_RE.fullmatch(work_id):
        errors.append(
            f"{_relative(work_dir, root)}: directory must be a lowercase hyphenated work ID"
        )

    plan_path = work_dir / "plan.md"
    progress_path = work_dir / "progress.md"
    steps_dir = work_dir / "steps"

    for required_path in (plan_path, progress_path, steps_dir):
        if not required_path.exists():
            errors.append(f"{_relative(required_path, root)}: required path is missing")
    if errors and not plan_path.exists() and not progress_path.exists():
        return errors

    plan = _read(plan_path, root, errors) if plan_path.is_file() else None
    plan_links: set[str] = set()
    if plan is not None:
        _require_markers(plan_path, plan, PLAN_MARKERS, root, errors)
        _check_no_dynamic_status(plan_path, plan, root, errors)
        _check_placeholders(plan_path, plan, root, errors)
        control = _parse_control_block(plan, "plan")
        if control is None:
            errors.append(
                f"{_relative(plan_path, root)}: missing tdd-skill:plan control block"
            )
        elif control.get("work_id") != work_id:
            errors.append(
                f"{_relative(plan_path, root)}: plan Work ID must match directory {work_id}"
            )
        plan_links = set(re.findall(r"\]\(steps/([^)]+\.md)\)", plan))
        if not plan_links:
            errors.append(f"{_relative(plan_path, root)}: no step links found")

    step_info: dict[str, str] = {}
    step_paths = sorted(steps_dir.glob("*.md")) if steps_dir.is_dir() else []
    if steps_dir.is_dir() and not step_paths:
        errors.append(f"{_relative(steps_dir, root)}: at least one step file is required")
    for step_path in step_paths:
        info = _validate_step_file(step_path, root, errors)
        if info is None:
            continue
        step_id, mode = info
        if step_id in step_info:
            errors.append(f"{_relative(step_path, root)}: duplicate step id {step_id}")
        step_info[step_id] = mode

    actual_names = {path.name for path in step_paths}
    for link in sorted(plan_links - actual_names):
        errors.append(f"{_relative(plan_path, root)}: linked step is missing: {link}")
    for name in sorted(actual_names - plan_links):
        errors.append(f"{_relative(steps_dir / name, root)}: step is not linked from plan.md")

    progress = (
        _read(progress_path, root, errors) if progress_path.is_file() else None
    )
    if progress is None:
        return errors

    _require_markers(progress_path, progress, PROGRESS_MARKERS, root, errors)
    _check_placeholders(progress_path, progress, root, errors)
    current = _section(progress, "current")
    evidence_section = _section(progress, "evidence")
    blockers_section = _section(progress, "blockers")

    current_fields = {
        "Work ID": _bullet_field(current, "Work ID"),
        "Work status": _bullet_field(current, "Work status"),
        "Current step": _bullet_field(current, "Current step"),
        "Step status": _bullet_field(current, "Step status"),
    }
    for label, value in current_fields.items():
        if value is None:
            errors.append(f"{_relative(progress_path, root)}: missing {label} field")

    progress_work_id = current_fields["Work ID"]
    work_status = current_fields["Work status"]
    current_step = current_fields["Current step"]
    step_status = current_fields["Step status"]

    if progress_work_id is not None and progress_work_id != work_id:
        errors.append(
            f"{_relative(progress_path, root)}: Work ID must match directory {work_id}"
        )
    if work_status is not None and work_status not in WORK_STATUSES:
        errors.append(
            f"{_relative(progress_path, root)}: invalid Work status {work_status}"
        )
    if step_status is not None and step_status not in STEP_STATUSES:
        errors.append(
            f"{_relative(progress_path, root)}: invalid Step status {step_status}"
        )

    evidence = {
        label: _bullet_field(evidence_section, label)
        for label in ("Baseline", "RED", "GREEN", "VERIFY", "Exemption")
    }
    for label, value in evidence.items():
        if value is None:
            errors.append(f"{_relative(progress_path, root)}: missing {label} field")

    if work_status == "done":
        if current_step != "none":
            errors.append(
                f"{_relative(progress_path, root)}: completed work must set Current step to none"
            )
        _require_evidence(work_dir, "VERIFY", evidence, root, errors)
        if step_status != "done":
            errors.append(
                f"{_relative(progress_path, root)}: completed work must set Step status to done"
            )
        blocker_entries = re.findall(r"(?m)^\s*[-*]\s+(.*?)\s*$", blockers_section)
        if any(
            entry.strip().lower().rstrip(".") not in {"none", "n/a"}
            for entry in blocker_entries
        ):
            errors.append(
                f"{_relative(progress_path, root)}: completed work cannot retain blockers"
            )
    elif current_step == "none":
        errors.append(
            f"{_relative(progress_path, root)}: active or blocked work needs a Current step"
        )
    elif current_step is not None:
        mode = step_info.get(current_step)
        if mode is None:
            errors.append(
                f"{_relative(progress_path, root)}: Current step {current_step} has no matching step file"
            )
        elif step_status is not None:
            _validate_current_evidence(
                work_dir, mode, step_status, evidence, root, errors
            )

    return errors


def validate_tree(project_root: str | Path) -> list[str]:
    """Return all documentation contract violations under a project root."""

    root = Path(project_root).resolve()
    tdd_root = root / "docs" / "tdd"
    if not tdd_root.is_dir():
        return ["docs/tdd: directory is missing"]

    work_dirs = sorted(
        path for path in tdd_root.iterdir() if path.is_dir() and not path.name.startswith(".")
    )
    if not work_dirs:
        return ["docs/tdd: no work-item directories found"]

    errors: list[str] = []
    for work_dir in work_dirs:
        errors.extend(_validate_work_item(work_dir, root))
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate docs/tdd work items created by tdd-skill."
    )
    parser.add_argument(
        "project_root",
        nargs="?",
        default=".",
        help="Project root containing docs/tdd (default: current directory)",
    )
    args = parser.parse_args(argv)

    errors = validate_tree(args.project_root)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("TDD documentation is valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
