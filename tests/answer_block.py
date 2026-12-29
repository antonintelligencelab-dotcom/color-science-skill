"""Check that a Command / Output block carries every warning the tool printed.

Usage: python tests/answer_block.py tool_output.json answer.md
"""
import json
import re
import sys


def missing_warnings(tool_output: dict, answer: str) -> list[str]:
    """Return what the `warnings:` line of the answer fails to carry; an empty list means complete."""
    lines = re.findall(r"(?m)^[ \t>*`-]*warnings:[ \t]*(.*)$", answer)
    if not lines:
        return ["no `warnings:` line"]
    expected = tool_output["warnings"]
    if not expected:
        return [] if any(line.strip(" `") == "none" for line in lines) else ["`warnings:` must be `none`"]
    # All warnings of one tool run must be on one line; a mention elsewhere does not count.
    return min(([w for w in expected if w not in line] for line in lines), key=len)


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as tool, open(sys.argv[2], encoding="utf-8") as answer:
        gaps = missing_warnings(json.load(tool), answer.read())
    print("complete" if not gaps else "MISSING: " + " | ".join(gaps))
    sys.exit(bool(gaps))
