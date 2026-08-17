from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SkillContractTests(unittest.TestCase):
    def test_skill_frontmatter_and_trigger_contract(self) -> None:
        content = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        match = re.match(r"\A---\n(.*?)\n---\n", content, re.DOTALL)

        self.assertIsNotNone(match, "SKILL.md must start with YAML frontmatter")
        assert match is not None
        keys = {
            line.split(":", 1)[0].strip()
            for line in match.group(1).splitlines()
            if ":" in line
        }
        self.assertEqual({"name", "description"}, keys)
        self.assertIn("name: tdd-skill", match.group(1))
        self.assertIn("feature", match.group(1).lower())
        self.assertIn("bug", match.group(1).lower())
        self.assertIn("refactor", match.group(1).lower())
        self.assertIn("resume", match.group(1).lower())

    def test_english_skill_contains_the_required_workflow_gates(self) -> None:
        content = (ROOT / "SKILL.md").read_text(encoding="utf-8")

        required_phrases = (
            "docs/tdd/<work-id>/",
            "assets/templates/plan.md",
            "assets/templates/step-behavior.md",
            "assets/templates/step-refactor.md",
            "assets/templates/step-exempt.md",
            "assets/templates/progress.md",
            "scripts/validate_tdd_docs.py",
            "RED",
            "GREEN",
            "fresh verification",
            "only mutable status source",
            "expected reason",
            "characterization",
            "explicit exemption",
        )
        for phrase in required_phrases:
            self.assertIn(phrase, content)

        self.assertIn(
            "Use `exempt` only when no meaningful executable test exists", content
        )
        self.assertIn("independently verifiable outcome", content)
        self.assertIn("mode-specific outline", content)
        self.assertIn("command, result summary, and exit status", content)
        lower_content = content.lower()
        self.assertIn("set work status to `done`", lower_content)
        self.assertIn("set current step to `none`", lower_content)

        self.assertIsNone(
            re.search(r"[\u3400-\u9fff]", content),
            "The executable SKILL.md must remain English-only",
        )

    def test_templates_keep_status_out_of_plan_and_step_files(self) -> None:
        plan = (ROOT / "assets/templates/plan.md").read_text(encoding="utf-8")
        behavior = (ROOT / "assets/templates/step-behavior.md").read_text(
            encoding="utf-8"
        )
        refactor = (ROOT / "assets/templates/step-refactor.md").read_text(
            encoding="utf-8"
        )
        exempt = (ROOT / "assets/templates/step-exempt.md").read_text(
            encoding="utf-8"
        )
        progress = (ROOT / "assets/templates/progress.md").read_text(encoding="utf-8")

        self.assertNotRegex(plan, r"(?m)^\s*- \[[ xX]\]")
        for step in (behavior, refactor, exempt):
            self.assertNotRegex(step, r"(?m)^\s*- \[[ xX]\]")
        self.assertIn("Work status:", progress)
        self.assertIn("Step status:", progress)
        self.assertIn("(steps/", plan, "Plan step references must be clickable")

        for marker in (
            "goal",
            "non-goals",
            "acceptance",
            "constraints",
            "dependencies",
            "steps",
        ):
            self.assertIn(f"<!-- tdd-skill:{marker} -->", plan)
        for marker in (
            "outcome",
            "behavior",
            "files",
            "red",
            "green",
            "refactor",
            "verify",
            "done",
        ):
            self.assertIn(f"<!-- tdd-skill:{marker} -->", behavior)
        for marker in (
            "outcome",
            "behavior",
            "files",
            "baseline",
            "changes",
            "verify",
            "done",
        ):
            self.assertIn(f"<!-- tdd-skill:{marker} -->", refactor)
        for marker in ("outcome", "files", "exemption", "changes", "verify", "done"):
            self.assertIn(f"<!-- tdd-skill:{marker} -->", exempt)
        self.assertIn("mode: behavior", behavior)
        self.assertIn("mode: refactor", refactor)
        self.assertIn("mode: exempt", exempt)
        self.assertNotIn("INDEPENDENTLY_TESTABLE_BEHAVIOR", plan)
        self.assertIn("INDEPENDENTLY_VERIFIABLE_OUTCOME", plan)
        self.assertIn("For Baseline, RED, and GREEN", progress)
        self.assertIn("Validation command or method:", exempt)
        self.assertIn("For VERIFY, record a command or manual method", progress)

        for marker in (
            "current",
            "evidence",
            "next",
            "blockers",
            "decisions",
            "history",
        ):
            self.assertIn(f"<!-- tdd-skill:{marker} -->", progress)

    def test_chinese_review_copy_exists_but_is_not_the_executable_skill(self) -> None:
        translation = (ROOT / "SKILL.zh-CN.md").read_text(encoding="utf-8")

        self.assertRegex(translation, r"[\u3400-\u9fff]")
        self.assertIn("docs/tdd/<work-id>/", translation)
        self.assertIn("RED", translation)
        self.assertIn("GREEN", translation)
        self.assertIn("仅供人工审阅", translation)
        self.assertIn("适用场景", translation)
        self.assertIn("可独立验证的结果", translation)
        self.assertIn("命令、结果摘要和退出状态", translation)
        self.assertIn("修改生产行为前", translation)

        lower_skill = (ROOT / "SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn(
            "if an actual blocker remains, do not set work status to `done`",
            lower_skill,
        )

    def test_openai_metadata_mentions_the_skill(self) -> None:
        content = (ROOT / "agents/openai.yaml").read_text(encoding="utf-8")

        self.assertIn('display_name: "TDD Workflow"', content)
        self.assertIn("$tdd-skill", content)


if __name__ == "__main__":
    unittest.main()
