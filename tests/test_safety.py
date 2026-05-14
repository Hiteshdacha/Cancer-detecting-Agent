from cancer_support_agent.schemas import PatientCase
from cancer_support_agent.triage import assess_case


def test_assessment_includes_safety_notice() -> None:
    result = assess_case(PatientCase(age=45, symptoms=["breast lump"]))

    assert "not a diagnosis" in result.safety_notice
    assert "breast cancer" in result.possible_cancer_types


def test_emergency_language_is_flagged() -> None:
    result = assess_case(PatientCase(age=70, symptoms=["coughing blood"]))

    assert any("Emergency-associated symptom" in flag for flag in result.urgent_flags)
    assert result.suggested_next_steps[0].startswith("Escalate immediately")
