"""Distribution contract: what a user installs must be self-consistent."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def _tool_examples() -> str:
    text = _read("SKILL.md")
    block = text.split("## Tool examples", 1)[1]
    return block.split("```", 2)[1]


class DistributionContract(unittest.TestCase):
    def test_user_requirements_are_runtime_only(self):
        req = [l.strip().lower() for l in _read("requirements.txt").splitlines() if l.strip() and not l.startswith("#")]
        self.assertTrue(any(l.startswith("numpy") for l in req))
        self.assertTrue(any(l.startswith("pillow") for l in req))
        self.assertFalse([l for l in req if l.startswith("pytest")], "pytest is a dev dependency")

    def test_dev_requirements_extend_runtime(self):
        dev = _read("requirements-dev.txt")
        self.assertIn("-r requirements.txt", dev)
        self.assertRegex(dev.lower(), r"(?m)^pytest")

    def test_ci_uses_dev_requirements(self):
        self.assertIn("requirements-dev.txt", _read(".github/workflows/tests.yml"))

    def test_skill_examples_do_not_assume_rec709(self):
        lines = [l for l in _tool_examples().splitlines() if "measure_roi" in l]
        self.assertIn("--mode screenshot", lines[0], "default example must be screenshot mode")
        for l in lines:
            if "source_frame" in l or "rec709" in l:
                self.assertIn("confirmed", l.lower(), "Rec.709 only with a confirmed source transform")

    def test_skill_examples_do_not_need_repository_only_files(self):
        self.assertNotIn("tests", _tool_examples())

    def test_readme_files_and_images_exist(self):
        for name in ("README.md", "README.ru.md"):
            targets = re.findall(r"\]\(([^)#]+)\)|src=\"([^\"]+)\"", _read(name))
            for target in (a or b for a, b in targets):
                if not target.startswith(("http", "../../")):
                    self.assertTrue((ROOT / target).exists(), f"{name} -> {target}")

    def test_readme_says_region_views_saves_crops(self):
        row = [l for l in _read("README.md").splitlines() if "scripts/region_views.py" in l][0]
        self.assertRegex(row.lower(), r"saves .*png")


if __name__ == "__main__":
    unittest.main()
