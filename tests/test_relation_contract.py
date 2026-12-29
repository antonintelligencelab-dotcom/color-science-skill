"""Contract tests for the experimental relationship planner. NOT behavioral validation of vision."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


class RelationshipPlannerContractTests(unittest.TestCase):
    def test_skill_routes_to_pair_hypothesis_reference(self):
        skill = read("SKILL.md")
        self.assertIn("references/relationship-hypotheses.md", skill)
        self.assertIn("## Discriminative Relationship Planner", skill)
        self.assertIn("discriminating relation", skill)

    def test_pair_choice_requires_alternative_causes(self):
        ref = read("references/relationship-hypotheses.md")
        for text in ["H0", "H1", "why this pair", "comparability", "confounders", "disconfirm"]:
            with self.subTest(term=text):
                self.assertIn(text, ref)

    def test_observation_only_overrides_formal_outcome(self):
        skill = read("SKILL.md")
        self.assertIn("OBSERVE_ONLY", skill)
        self.assertIn("DIAGNOSE", skill)
        self.assertIn("CREATIVE", skill)
        self.assertIn("Do not emit a formal NO_CHANGE / VERIFY / CHANGE verdict", skill)
        for term in ["## Evidence Gate", "## Decision Outcomes", "LOOK_EXPERIMENT"]:
            self.assertIn(term, skill)

    def test_not_skin_specific_and_not_forced_defect(self):
        ref = read("references/relationship-hypotheses.md")
        for text in ["skin", "fabric", "shadow", "highlight", "background", "no candidate", "not equal hue"]:
            with self.subTest(term=text):
                self.assertIn(text, ref)

    def test_visual_provenance_and_scope_safety(self):
        ref = read("references/relationship-hypotheses.md")
        for text in ["pixel coordinates", "source provenance", "FCP scopes", "annotated", "native pixels"]:
            with self.subTest(term=text):
                self.assertIn(text, ref)

if __name__ == "__main__":
    unittest.main()
