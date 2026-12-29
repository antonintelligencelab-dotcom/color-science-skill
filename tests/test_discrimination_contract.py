"""Static instruction-contract tests, NOT vision behavior tests.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "SKILL.md"
REFERENCE = ROOT / "references" / "relationship-hypotheses.md"


def section(text: str) -> str:
    return text.split("## Discriminative Evidence Validation", 1)[1] if "## Discriminative Evidence Validation" in text else ""


def test_skill_routes_validation_without_replacing_evidence_gate():
    skill = SKILL.read_text(encoding="utf-8")
    assert "Discriminative Evidence Validation" in skill
    assert "references/relationship-hypotheses.md" in skill
    assert "## Evidence Gate" in skill
    assert "## Decision Outcomes" in skill


def test_predictions_are_prospective_and_different_before_sampling():
    ref = section(REFERENCE.read_text(encoding="utf-8"))
    assert "H0 predicted observation" in ref
    assert "H1 predicted observation" in ref
    assert "before sampling" in ref
    assert "different observable outcomes" in ref


def test_uninformative_pair_cannot_confirm_normal_h0():
    ref = section(REFERENCE.read_text(encoding="utf-8"))
    assert "PAIR_INCONCLUSIVE" in ref
    assert "PAIR_DISCRIMINATING" in ref
    assert "low comparability" in ref
    assert "does not confirm H0" in ref
    assert "choose another pair" in ref


def test_feathered_object_wide_tint_does_not_require_hard_boundary():
    ref = section(REFERENCE.read_text(encoding="utf-8"))
    assert "smooth object-wide" in ref
    assert "feathered" in ref
    assert "absence of a sharp boundary" in ref
    assert "does not rule out" in ref


def test_context_roi_and_measurement_roi_semantics_distinct():
    ref = section(REFERENCE.read_text(encoding="utf-8"))
    assert "Context ROI" in ref
    assert "Measurement ROI" in ref
    assert "mixed-material" in ref
    assert "not pure-material evidence" in ref


def test_sample_scope_must_not_be_generalized_to_entire_object():
    ref = section(REFERENCE.read_text(encoding="utf-8"))
    assert "single forehead" in ref
    assert "whole face" in ref
    assert "sampled region" in ref
    assert "entire object" in ref


def test_diverse_materials_healthy_styles_and_stop_rule():
    ref = section(REFERENCE.read_text(encoding="utf-8"))
    for cue in ["fabric", "shadow", "highlight", "background", "healthy", "stylized", "stop after", "no forced issue"]:
        assert cue in ref, cue


def test_observation_only_still_excludes_formal_outcomes():
    skill = SKILL.read_text(encoding="utf-8")
    ref = section(REFERENCE.read_text(encoding="utf-8"))
    assert "OBSERVE_ONLY" in skill and "DIAGNOSE" in skill and "CREATIVE" in skill
    assert "Do not emit a formal NO_CHANGE / VERIFY / CHANGE verdict" in skill
    assert "No new user-facing verdict" in ref
    assert "LOOK_EXPERIMENT" in skill
