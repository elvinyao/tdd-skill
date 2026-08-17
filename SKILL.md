---
name: tdd-skill
description: Manage multi-step software changes with concise documentation under docs/tdd and enforce evidence-based test-first development. Use when implementing or modifying a feature, fixing a bug, preserving behavior during a refactor, or when users want to resume planned development that needs a plan, per-step outlines, progress tracking, RED-GREEN-REFACTOR gates, and fresh verification.
---

# TDD Workflow

## Core contract

Keep the workflow small, recoverable, and evidence-based.

- Keep every generated planning and progress artifact under `docs/tdd/<work-id>/`.
- Treat `progress.md` as the only mutable status source. Keep status checkboxes out of plans and step files.
- Do not modify production behavior before creating a focused test and observing it fail for the expected reason.
- Write the minimum production change that makes the focused test pass.
- Refactor only while tests remain green.
- Make no completion claim without fresh verification evidence.
- Follow repository instructions for editing, execution, testing, and source control.
- Preserve user changes. If this workflow is violated, undo only changes made during the violating attempt.

## Create or resume the work item

1. Read repository instructions and inspect the existing test setup.
2. Choose a short lowercase hyphenated `<work-id>` that remains stable for the change.
3. Resume an existing `docs/tdd/<work-id>/progress.md` when it matches the requested work. Read its plan and current step before editing code.
4. Otherwise, create this structure from the bundled templates:

```text
docs/tdd/<work-id>/
├── plan.md
├── steps/
│   ├── 001-<step-slug>.md
│   └── ...
└── progress.md
```

Use `assets/templates/plan.md`, `assets/templates/progress.md`, and the mode-specific step template:

- `assets/templates/step-behavior.md` for observable behavior changes.
- `assets/templates/step-refactor.md` for behavior-preserving structural work.
- `assets/templates/step-exempt.md` when no meaningful executable test exists.

Replace every `{{PLACEHOLDER}}`. Preserve the `tdd-skill` markers and the canonical progress field labels so the validator can read them. Write prose in the user's or project's language.

5. Run the repository-appropriate baseline tests before changing behavior. Record the command, result summary, and exit status in `progress.md`. If the baseline is already red, distinguish pre-existing failures from the new expected RED.
6. Keep exactly one current step. Split steps by independently verifiable outcome, not by elapsed time or technical layer.

Keep documents as outlines:

- `plan.md`: goal, non-goals, acceptance conditions, global constraints, dependencies, and ordered clickable step references.
- `steps/*.md`: one independently verifiable outcome with the mode-specific outline from its template. Include RED/GREEN details only for `behavior`, characterization coverage for `refactor`, or an exemption reason for `exempt`.
- `progress.md`: current state, compact evidence, next action, blockers, decisions, and brief completed-step history. Never paste full command logs.

## Select the step mode

Set one mode in the step control block:

- `behavior`: Use for features, bug fixes, and any observable behavior change. Require a newly observed RED before production edits.
- `refactor`: Use only when preserving behavior. Establish or add characterization coverage, verify a green baseline, make small structural changes, and keep tests green. Do not manufacture a fake RED.
- `exempt`: Use `exempt` only when no meaningful executable test exists—for example, for some documentation, generated-artifact, or configuration changes. Record an explicit exemption reason and run the strongest relevant validation. Ask the user before using an exemption when its legitimacy is unclear.

Use `pending -> in_progress -> red_verified -> green_verified -> done` for `behavior`. Use `pending -> in_progress -> done` for `refactor` and `exempt`. Any mode may move to `blocked` when safe progress is impossible.

## Execute a behavior step

Advance one state at a time and update `progress.md` after observing evidence.

### 1. RED

1. Mark the step `in_progress`.
2. Add or change one focused test that describes the next required behavior.
3. Name the production change that would make the test pass.
4. Run the focused test before editing production behavior.
5. Confirm it fails, not merely errors, because the behavior is missing or incorrect.
6. Record the command, concise failure reason, and exit status, then mark `red_verified`.

If the test passes immediately, strengthen or correct it. If it fails because of syntax, imports, fixtures, or environment setup, fix the test setup and rerun until the expected RED is observed.

### 2. GREEN

1. Make only the production change needed for the verified failing test.
2. Do not add speculative features or unrelated cleanup.
3. Run the focused test and confirm it passes.
4. Run nearby tests when the change can affect them.
5. Record the command, result summary, and exit status, then mark `green_verified`.

Fix production code when a valid test remains red. Change the test only when the requirement or the test itself is wrong, and record that decision.

### 3. REFACTOR

1. Remove duplication, improve names, or simplify structure without adding behavior.
2. Rerun the focused and nearby tests after each meaningful cleanup.
3. Return to GREEN immediately if any test fails.

### 4. VERIFY

1. Run the strongest relevant suite permitted by repository instructions.
2. Read the full result and exit status.
3. Check both scope compliance and test quality:
   - Confirm every acceptance condition is implemented and no unrequested behavior was added.
   - Confirm tests exercise observable behavior and would fail if the production behavior regressed.
4. Record the command, result summary, and exit status in `progress.md` without pasting the full log.
5. Mark the step `done` only after the evidence is fresh and complete.
6. Append a compact history entry before advancing to the next step.

## Execute refactor and exempt steps

For `refactor`, use the mode-specific template, verify the characterization baseline before production edits, make only behavior-preserving changes, and run the listed verification after every meaningful change. Record command, result summary, and exit status for baseline and final VERIFY evidence; do not add RED or GREEN evidence merely to satisfy the form.

For `exempt`, use the mode-specific template, record why no meaningful executable test exists before making the change, keep the scope narrow, and perform the strongest available validation. Record the validation command or manual method and its result; include an exit status when a command was executed. Record the exemption reason and VERIFY evidence before marking the step done.

## Complete the work item

After the final step:

1. Append that step's evidence summary to History.
2. Run or perform the strongest final verification and record fresh VERIFY evidence: use a relevant or full suite for executable behavior, or a documented manual method for an exempt change.
3. Set Work status to `done`.
4. Set Current step to `none` and Step status to `done`.
5. Set Next to `None`. Record accepted limitations in Decisions. If an actual blocker remains, do not set Work status to `done`.
6. Re-run the documentation validator before claiming completion.

## Handle deviations and blockers

- Update the plan or step outline before implementing a newly discovered requirement. Record the decision in progress.
- Mark the work or step `blocked` and state the concrete blocker when safe progress is impossible. Do not guess through missing requirements or repeated verification failure.
- If production behavior was written before a verified RED, remove only that attempt's production changes and restart from the test. Do not delete or revert pre-existing user work.
- Do not trust stale test output, an earlier session, or another agent's success report. Re-run the proof command yourself before advancing or claiming completion.

## Validate the documentation

Run `scripts/validate_tdd_docs.py` from this skill against the project root after creating the documents and before completion. Invoke it through the repository's required execution mechanism.

```text
python <skill-directory>/scripts/validate_tdd_docs.py <project-root>
```

Fix structural or evidence errors before continuing. The validator checks document placement, stable markers, work and step identifiers, single-source status rules, and the evidence required by each step mode.
