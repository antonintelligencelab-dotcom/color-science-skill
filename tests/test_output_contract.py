"""Answer contract: numeric measurements must show the command and verifiable tool output."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _skill() -> str:
    return (ROOT / "SKILL.md").read_text(encoding="utf-8")


def _section(title: str) -> str:
    text = _skill()
    head = f"## {title}"
    if head not in text:
        return ""
    body = text.split(head, 1)[1]
    return body.split("\n## ", 1)[0]


class OutputContract(unittest.TestCase):
    def test_capability_check_requires_command_and_output_for_numbers(self):
        cap = _section("Capability check (once per conversation, any assistant or app)")
        self.assertIn("Command / Output", cap)
        self.assertRegex(cap.lower(), r"numeric measurement")

    def test_command_output_block_exists_with_required_fields(self):
        block = _section("Command / Output block")
        self.assertTrue(block, "SKILL.md needs a '## Command / Output block' section")
        for field in ("Command:", "exact numbers", "mode", "pixel provenance", "limits", "tool.git_blob_sha1"):
            self.assertIn(field, block)
        self.assertRegex(block.lower(), r"verbatim|literal")
        self.assertRegex(block.lower(), r"no rounding|without rounding|not rounded")
        self.assertRegex(block.lower(), r"never .*memory|not .*from memory")

    def test_no_tool_run_means_no_measured_numbers(self):
        block = _section("Command / Output block")
        self.assertRegex(block, r"OBSERVE_ONLY")
        self.assertRegex(block.lower(), r"without a tool run.*not.*measured|never call .*measured")

    def test_source_frame_needs_user_confirmation(self):
        block = _section("Command / Output block")
        self.assertRegex(block, r"source_frame")
        self.assertRegex(block.lower(), r"confirm")
        self.assertRegex(block, r"Rec\.709")
        for unit in ("IRE", "nits"):
            self.assertIn(unit, block)

    def test_output_contract_points_to_block(self):
        self.assertIn("Command / Output", _section("Evidence and output contract"))

    def test_no_change_and_verify_still_possible_without_code(self):
        s = _skill()
        block = _section("Command / Output block")
        self.assertRegex(block, r"NO_CHANGE")
        self.assertRegex(block, r"VERIFY")
        self.assertRegex(block.lower(), r"without running code|without code")
        self.assertIn("A pure creative or observation question needs no code check.", s)

    def test_block_example_is_not_a_hardcoded_result(self):
        block = _section("Command / Output block")
        # the example must use placeholders, never real numbers that a model could copy
        self.assertNotRegex(block, r"\b\d{2,3}\.\d{3}\b")
        self.assertNotRegex(block, r"\b[0-9a-f]{40}\b")


if __name__ == "__main__":
    unittest.main()
