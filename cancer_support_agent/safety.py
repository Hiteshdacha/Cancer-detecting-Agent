SAFETY_NOTICE = (
    "Clinical decision-support only. This output is not a diagnosis, does not "
    "replace clinician judgment, and should be reviewed by a qualified medical "
    "professional before any patient-care decision."
)


EMERGENCY_TERMS = {
    "severe bleeding",
    "coughing blood",
    "vomiting blood",
    "seizure",
    "new paralysis",
    "confusion",
    "severe headache",
    "shortness of breath",
    "chest pain",
}


def normalize_text(value: str) -> str:
    return " ".join(value.lower().strip().split())


def detect_emergency_language(symptoms: list[str], imaging_summary: str | None) -> list[str]:
    text_parts = symptoms[:]
    if imaging_summary:
        text_parts.append(imaging_summary)

    joined = normalize_text(" ".join(text_parts))
    return sorted(term for term in EMERGENCY_TERMS if term in joined)


def base_next_steps(has_emergency_flags: bool) -> list[str]:
    if has_emergency_flags:
        return [
            "Escalate immediately according to local emergency and oncology protocols.",
            "Ask a clinician to review the case before any non-urgent workflow continues.",
        ]

    return [
        "Have a clinician review the summarized findings and decide whether urgent referral is needed.",
        "Collect missing structured details: symptom onset, exam findings, family history, prior cancer history, medications, and relevant labs.",
        "Attach source reports for imaging and pathology instead of relying only on free-text summaries.",
    ]
