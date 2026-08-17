from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VALIDATOR_PATH = ROOT / "scripts/validate_tdd_docs.py"
SPEC = importlib.util.spec_from_file_location("validate_tdd_docs", VALIDATOR_PATH)
assert SPEC is not None and SPEC.loader is not None
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


PLAN = """<!-- tdd-skill:plan
work_id: sample-change
-->
# Plan: Sample change

<!-- tdd-skill:goal -->
## Goal
- Deliver one observable behavior.

<!-- tdd-skill:non-goals -->
## Non-goals
- Avoid unrelated cleanup.

<!-- tdd-skill:acceptance -->
## Acceptance
- The public behavior is verified.

<!-- tdd-skill:constraints -->
## Constraints
- Follow repository instructions.

<!-- tdd-skill:dependencies -->
## Dependencies
- None.

<!-- tdd-skill:steps -->
## Steps
1. `001` — Add the behavior — [steps/001-add-behavior.md](steps/001-add-behavior.md)
"""

STEP = """<!-- tdd-skill:step
id: 001
mode: behavior
-->
# Step 001: Add the behavior

<!-- tdd-skill:outcome -->
## Outcome
- Expose the requested behavior.

<!-- tdd-skill:behavior -->
## Behavior
- Given an input, return the expected result.

<!-- tdd-skill:files -->
## Files
- Test: `tests/test_sample.py`
- Production: `src/sample.py`

<!-- tdd-skill:red -->
## RED
- Test: `test_sample_behavior`
- Command: `pytest tests/test_sample.py -q`
- Expected failure: The behavior is not implemented.

<!-- tdd-skill:green -->
## GREEN
- Minimal change: Implement only the requested behavior.

<!-- tdd-skill:refactor -->
## Refactor
- Allowed cleanup: Remove local duplication only.

<!-- tdd-skill:verify -->
## Verify
- Focused: `pytest tests/test_sample.py -q`
- Relevant/full: `pytest -q`

<!-- tdd-skill:done -->
## Done
- Acceptance condition is met with fresh evidence.
"""

REFACTOR_STEP = """<!-- tdd-skill:step
id: 001
mode: refactor
-->
# Step 001: Refactor internals

<!-- tdd-skill:outcome -->
## Outcome
- Simplify internals without changing behavior.

<!-- tdd-skill:behavior -->
## Preserved behavior
- Public results remain unchanged.

<!-- tdd-skill:files -->
## Files
- Characterization test: `tests/test_sample.py`
- Production: `src/sample.py`

<!-- tdd-skill:baseline -->
## Baseline
- Command: `pytest -q`
- Expected result: Existing behavior stays green.

<!-- tdd-skill:changes -->
## Changes
- Boundary: Rename and extract one internal helper.

<!-- tdd-skill:verify -->
## Verify
- Relevant/full: `pytest -q`

<!-- tdd-skill:done -->
## Done
- Behavior remains green after the structural change.
"""

EXEMPT_STEP = """<!-- tdd-skill:step
id: 001
mode: exempt
-->
# Step 001: Update documentation

<!-- tdd-skill:outcome -->
## Outcome
- Correct the user-facing documentation.

<!-- tdd-skill:files -->
## Files
- Change: `docs/usage.md`

<!-- tdd-skill:exemption -->
## Exemption
- Reason: No executable behavior changes.

<!-- tdd-skill:changes -->
## Changes
- Boundary: Correct only the requested paragraph.

<!-- tdd-skill:verify -->
## Verify
- Strongest validation: `markdownlint docs/usage.md`

<!-- tdd-skill:done -->
## Done
- Documentation validation passes.
"""


def progress(
    *,
    work_status: str = "active",
    current_step: str = "001",
    step_status: str = "done",
    baseline: str = "`pytest -q` -> 12 passed, exit 0",
    red: str = "focused test -> failed for missing behavior",
    green: str = "focused test -> passed, exit 0",
    verify: str = "`pytest -q` -> 13 passed, exit 0",
    exemption: str = "n/a",
    blockers: str = "None.",
) -> str:
    return f"""# Progress: Sample change

<!-- tdd-skill:current -->
## Current
- Work ID: `sample-change`
- Work status: `{work_status}`
- Current step: `{current_step}`
- Step status: `{step_status}`

<!-- tdd-skill:evidence -->
## Evidence
- Baseline: {baseline}
- RED: {red}
- GREEN: {green}
- VERIFY: {verify}
- Exemption: {exemption}

<!-- tdd-skill:next -->
## Next
- Archive this step in history.

<!-- tdd-skill:blockers -->
## Blockers
- {blockers}

<!-- tdd-skill:decisions -->
## Decisions
- None.

<!-- tdd-skill:history -->
## History
- None yet.
"""


class ValidatorTests(unittest.TestCase):
    def make_work_item(
        self,
        root: Path,
        *,
        plan: str = PLAN,
        step: str = STEP,
        progress_text: str | None = None,
    ) -> Path:
        work_dir = root / "docs/tdd/sample-change"
        steps_dir = work_dir / "steps"
        steps_dir.mkdir(parents=True)
        (work_dir / "plan.md").write_text(plan, encoding="utf-8")
        (work_dir / "progress.md").write_text(
            progress_text if progress_text is not None else progress(),
            encoding="utf-8",
        )
        (steps_dir / "001-add-behavior.md").write_text(step, encoding="utf-8")
        return work_dir

    def test_completed_behavior_step_accepts_compact_red_green_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_work_item(root)

            self.assertEqual([], VALIDATOR.validate_tree(root))

    def test_completed_behavior_step_requires_red_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_work_item(root, progress_text=progress(red="pending"))

            errors = VALIDATOR.validate_tree(root)

            self.assertTrue(any("RED evidence" in error for error in errors), errors)

    def test_plan_rejects_duplicate_checkbox_status(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_work_item(root, plan=PLAN + "\n- [ ] duplicate status\n")

            errors = VALIDATOR.validate_tree(root)

            self.assertTrue(any("task-list checkbox" in error for error in errors), errors)

    def test_refactor_step_uses_green_baseline_instead_of_fake_red(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_work_item(
                root,
                step=REFACTOR_STEP,
                progress_text=progress(red="not required", green="not required"),
            )

            self.assertEqual([], VALIDATOR.validate_tree(root))

    def test_exempt_step_requires_reason_and_verification(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_work_item(
                root,
                step=EXEMPT_STEP,
                progress_text=progress(
                    red="not required",
                    green="not required",
                    exemption="n/a",
                ),
            )

            errors = VALIDATOR.validate_tree(root)

            self.assertTrue(any("exemption reason" in error for error in errors), errors)

    def test_work_id_must_match_its_directory(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_work_item(
                root,
                progress_text=progress().replace("`sample-change`", "`other-change`", 1),
            )

            errors = VALIDATOR.validate_tree(root)

            self.assertTrue(any("Work ID" in error for error in errors), errors)

    def test_completed_work_item_has_no_current_step_and_keeps_final_verify(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_work_item(
                root,
                progress_text=progress(
                    work_status="done",
                    current_step="none",
                    step_status="done",
                    red="not required",
                    green="not required",
                ),
            )

            self.assertEqual([], VALIDATOR.validate_tree(root))

    def test_completed_work_item_cannot_retain_an_actual_blocker(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_work_item(
                root,
                progress_text=progress(
                    work_status="done",
                    current_step="none",
                    step_status="done",
                    blockers="Waiting for an unavailable dependency.",
                ),
            )

            errors = VALIDATOR.validate_tree(root)

            self.assertTrue(
                any("completed work cannot retain blockers" in error for error in errors),
                errors,
            )


if __name__ == "__main__":
    unittest.main()
