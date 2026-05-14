from __future__ import annotations

from cancer_support_agent.knowledge_base import retrieve_evidence
from cancer_support_agent.safety import SAFETY_NOTICE, base_next_steps, detect_emergency_language, normalize_text
from cancer_support_agent.schemas import AgentAssessment, PatientCase


CANCER_HINTS = {
    "breast cancer": {
        "breast lump",
        "nipple discharge",
        "spiculated mass",
        "breast pain",
        "axillary lymph node",
    },
    "lung cancer": {
        "persistent cough",
        "coughing blood",
        "hemoptysis",
        "lung nodule",
        "shortness of breath",
        "chest pain",
    },
    "colorectal cancer": {
        "blood in stool",
        "rectal bleeding",
        "change in bowel habits",
        "iron deficiency",
        "abdominal pain",
    },
    "skin cancer": {
        "changing mole",
        "irregular mole",
        "non-healing skin lesion",
        "melanoma",
    },
    "blood cancer": {
        "night sweats",
        "unexplained weight loss",
        "easy bruising",
        "lymph node",
        "fatigue",
    },
    "brain or central nervous system cancer": {
        "seizure",
        "new headache",
        "vision changes",
        "new paralysis",
        "confusion",
    },
}


GENERAL_RED_FLAGS = {
    "unexplained weight loss",
    "night sweats",
    "persistent fever",
    "new lump",
    "blood in stool",
    "coughing blood",
    "persistent cough",
    "non-healing skin lesion",
}


def _case_text(case: PatientCase) -> str:
    parts = [*case.symptoms, *case.history]
    if case.imaging_summary:
        parts.append(case.imaging_summary)
    if case.pathology_summary:
        parts.append(case.pathology_summary)
    return normalize_text(" ".join(parts))


def _extract_findings(case_text: str) -> list[str]:
    findings = []
    terms = sorted(GENERAL_RED_FLAGS | {hint for hints in CANCER_HINTS.values() for hint in hints})
    for term in terms:
        if term in case_text:
            findings.append(term)
    return findings


def assess_case(
    case: PatientCase,
    uploaded_files: list[str] | None = None,
    supplemental_findings: list[str] | None = None,
) -> AgentAssessment:
    case_text = _case_text(case)
    emergency_matches = detect_emergency_language(case.symptoms, case.imaging_summary)

    urgent_flags = [flag for flag in sorted(GENERAL_RED_FLAGS) if flag in case_text]
    urgent_flags.extend(f"Emergency-associated symptom: {flag}" for flag in emergency_matches)

    possible_types = []
    for cancer_type, hints in CANCER_HINTS.items():
        if any(hint in case_text for hint in hints):
            possible_types.append(cancer_type)

    if not possible_types:
        possible_types.append("insufficient information for cancer-type suggestion")

    next_steps = base_next_steps(bool(emergency_matches))
    if case.pathology_summary:
        next_steps.append("Prioritize clinician review of pathology because tissue diagnosis usually drives cancer classification.")
    else:
        next_steps.append("If clinically appropriate, consider referral pathways for diagnostic imaging, biopsy, or specialist evaluation.")

    return AgentAssessment(
        safety_notice=SAFETY_NOTICE,
        urgent_flags=urgent_flags,
        possible_cancer_types=possible_types,
        suggested_next_steps=next_steps,
        evidence=retrieve_evidence(possible_types),
        uncertainty="This is a rule-based prototype. It cannot confirm or exclude cancer.",
        uploaded_files=uploaded_files or [],
        extracted_findings=[*_extract_findings(case_text), *(supplemental_findings or [])],
    )
