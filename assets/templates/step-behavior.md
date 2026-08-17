<!-- tdd-skill:step
id: {{STEP_ID}}
mode: behavior
-->
# Step {{STEP_ID}}: {{TITLE}}

<!-- tdd-skill:outcome -->
## Outcome

- {{ONE_OBSERVABLE_RESULT}}

<!-- tdd-skill:behavior -->
## Behavior

- Given {{STARTING_CONTEXT}}, when {{ACTION}}, then {{OBSERVABLE_RESULT}}.

<!-- tdd-skill:files -->
## Files

- Test: `{{TEST_PATH}}`
- Production: `{{PRODUCTION_PATH}}`

<!-- tdd-skill:red -->
## RED

- Test: `{{TEST_NAME}}`
- Command: `{{FOCUSED_TEST_COMMAND}}`
- Expected failure: {{MISSING_OR_INCORRECT_BEHAVIOR}}

<!-- tdd-skill:green -->
## GREEN

- Minimal change: {{SMALLEST_IMPLEMENTATION_BOUNDARY}}

<!-- tdd-skill:refactor -->
## Refactor

- Allowed cleanup: {{BEHAVIOR_PRESERVING_CLEANUP_OR_NONE}}

<!-- tdd-skill:verify -->
## Verify

- Focused: `{{FOCUSED_TEST_COMMAND}}`
- Relevant/full: `{{RELEVANT_OR_FULL_TEST_COMMAND}}`

<!-- tdd-skill:done -->
## Done

- {{STEP_ACCEPTANCE_CONDITION}}
