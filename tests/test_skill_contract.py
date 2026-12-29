"""Static documentation-contract regression checks; NOT fresh-model behavior tests."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
def read(path): return (ROOT / path).read_text(encoding="utf-8")

class SkillContractTests(unittest.TestCase):
    def test_evidence_gate_exists(self):
        s = read("SKILL.md")
        self.assertIn("## Evidence Gate", s)
        for term in ("observable evidence", "user-artistic goal", "side effects", "reversal"):
            self.assertIn(term, s)
    def test_three_exclusive_outcomes_and_creative_mode(self):
        s=read("SKILL.md")
        for term in ("## Decision Outcomes", "NO_CHANGE", "VERIFY", "CHANGE", "LOOK_EXPERIMENT", "NO CHANGE is a final decision"):
            self.assertIn(term,s)
    def test_inspector_awareness(self):
        s=read("SKILL.md")
        ref=read("references/nle/fcp-11.md")
        for term in ("## Inspector Awareness", "Video Inspector", "Color Inspector"):
            self.assertIn(term,s)
        self.assertIn("Inspector evidence matrix",ref)
    def test_cinematography_and_temporal_gates(self):
        s=read("SKILL.md")
        self.assertIn("## Cinematography Pass",s)
        self.assertIn("## Temporal Evidence Gate",s)
        ref=read("references/light-and-cinematography.md")
        self.assertIn("six-part cinematography scan",ref)
    def test_scope_and_secondary_guard(self):
        self.assertIn("evidence-to-action mapping",read("references/diagnostic-scope-methods.md"))
        self.assertIn("Secondary gate",read("references/primary-secondary.md"))
    def test_project_label_contract(self):
        ref=read("references/project-overlay-contract.md")
        self.assertIn("[FACT]",ref)
        self.assertIn("[PRACTICE]",ref)
        self.assertIn("[HEURISTIC]",ref)
        self.assertIn("[LOOK]",ref)
        self.assertIn("[TEST]",ref)
if __name__ == "__main__":
    unittest.main()
