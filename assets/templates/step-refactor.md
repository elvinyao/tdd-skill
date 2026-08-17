<!-- tdd-skill:step
id: {{STEP_ID}}
mode: refactor
-->
# Step {{STEP_ID}}: {{TITLE}}

<!-- tdd-skill:outcome -->
## Outcome

- {{STRUCTURAL_RESULT_WITHOUT_BEHAVIOR_CHANGE}}

<!-- tdd-skill:behavior -->
## Preserved behavior

- {{OBSERVABLE_BEHAVIOR_THAT_MUST_NOT_CHANGE}}

<!-- tdd-skill:files -->
## Files

- Characterization test: `{{TEST_PATH}}`
- Production: `{{PRODUCTION_PATH}}`

<!-- tdd-skill:baseline -->
## Baseline

- Coverage: {{EXISTING_OR_NEW_CHARACTERIZATION_TEST}}
- Command: `{{BASELINE_TEST_COMMAND}}`
- Expected result: PASS before structural changes.

<!-- tdd-skill:changes -->
## Changes

- Boundary: {{SMALL_BEHAVIOR_PRESERVING_CHANGE}}

<!-- tdd-skill:verify -->
## Verify

- Focused: `{{FOCUSED_TEST_COMMAND}}`
- Relevant/full: `{{RELEVANT_OR_FULL_TEST_COMMAND}}`

<!-- tdd-skill:done -->
## Done

- {{STRUCTURE_IMPROVES_AND_BEHAVIOR_REMAINS_GREEN}}
