import json

from fastapi.testclient import TestClient

from cancer_support_agent.app import app


def test_analyze_endpoint_accepts_report_text_file() -> None:
    client = TestClient(app)
    patient_case = {
        "age": 61,
        "sex": "female",
        "symptoms": ["night sweats"],
        "duration_weeks": 8,
        "history": [],
        "labs": {},
        "imaging_summary": None,
        "pathology_summary": None,
    }

    response = client.post(
        "/api/analyze",
        data={"patient_case": json.dumps(patient_case)},
        files={"files": ("report.txt", b"spiculated mass and breast lump", "text/plain")},
    )

    assert response.status_code == 200
    payload = response.json()
    assert "breast cancer" in payload["possible_cancer_types"]
    assert payload["uploaded_files"] == ["report.txt"]
