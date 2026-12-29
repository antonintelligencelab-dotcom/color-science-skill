import unittest
from scripts.scope_context import classify_scope


class ScopeTests(unittest.TestCase):
    def test_fcp_pq_luminance_uses_nits(self):
        s=classify_scope('fcp','waveform','luminance','pq','nits','11.1.1')
        self.assertEqual(s['status'],'INTERPRETABLE')
        self.assertEqual(s['quantity'],'HDR display luminance')

    def test_fcp_pq_luma_is_incompatible(self):
        s=classify_scope('fcp','waveform','luma','pq','ire','11.1.1')
        self.assertEqual(s['status'],'CONTEXT_CONFLICT')

    def test_unknown_units_requires_context(self):
        s=classify_scope('resolve','waveform','luma','rec709',None,'20')
        self.assertEqual(s['status'],'NEEDS_CONTEXT')

    def test_premiere_clamp_does_not_modify_video(self):
        s=classify_scope('premiere','waveform','luma','rec709','ire','2026',clamp=True)
        self.assertIn('display only',s['limitations'].lower())

    def test_unknown_version_is_not_assumed(self):
        s=classify_scope('fcp','vectorscope','vector','rec709','relative',None)
        self.assertEqual(s['version_status'],'UNVERIFIED')

if __name__=='__main__':unittest.main()
