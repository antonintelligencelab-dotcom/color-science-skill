"""Static specification checks. No model behavior is asserted."""
from pathlib import Path
import re
import unittest
ROOT=Path(__file__).resolve().parents[1]
def read(path): return (ROOT/path).read_text(encoding='utf-8')

class MicroPerceptionContractTests(unittest.TestCase):
    def test_micro_pass_is_conditional_and_preserves_evidence(self):
        s=read('SKILL.md')
        self.assertIn('## Micro-Perception Pass (experimental)',s)
        self.assertIn('references/micro-perception.md',s)
        for term in ('## Evidence Gate','## Decision Outcomes','NO_CHANGE','VERIFY','CHANGE','LOOK_EXPERIMENT'):
            self.assertIn(term,s)
        self.assertIn('Do not infer a defect merely because you cropped',s)

    def test_global_local_surround_order_and_exclusions(self):
        s=read('references/micro-perception.md')
        for term in ('GLOBAL','REGION','SURROUND','RELATIONSHIPS','EVIDENCE','DECISION'):
            self.assertIn(term,s)
        self.assertIn('1–4',s)
        self.assertIn('not a colorimetric measurement',s)
        self.assertIn('no automatic corrections',s)
        self.assertIn('source media remain unchanged',s)

    def test_no_forced_face_or_numeric_metric_as_artistic_oracle(self):
        s=read('references/micro-perception.md')
        self.assertIn('not necessarily skin',s)
        self.assertIn('do not equate',s)
        self.assertIn('creative intent',s)

if __name__=='__main__':unittest.main()
