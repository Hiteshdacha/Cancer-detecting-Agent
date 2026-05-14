import json
from pathlib import Path

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from cancer_support_agent.report_analyzer import summarize_uploads
from cancer_support_agent.schemas import AgentAssessment, PatientCase
from cancer_support_agent.triage import assess_case


app = FastAPI(
    title="Cancer Support Agent",
    version="0.1.0",
    description="Clinical decision-support prototype for oncology case organization.",
)

STATIC_DIR = Path(__file__).resolve().parent.parent / "web"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", response_class=FileResponse)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/assess", response_model=AgentAssessment)
def assess(patient_case: PatientCase) -> AgentAssessment:
    return assess_case(patient_case)


@app.post("/api/analyze", response_model=AgentAssessment)
async def analyze_case(
    patient_case: str = Form(...),
    files: list[UploadFile] = File(default_factory=list),
) -> AgentAssessment:
    case = PatientCase.model_validate(json.loads(patient_case))
    uploaded_study = await summarize_uploads(files)

    imaging_summary = " ".join(
        part
        for part in [
            case.imaging_summary,
            uploaded_study.extracted_text,
            " ".join(uploaded_study.image_notes),
        ]
        if part
    )
    enriched_case = case.model_copy(update={"imaging_summary": imaging_summary or case.imaging_summary})

    supplemental_findings = [*uploaded_study.image_notes, *uploaded_study.report_notes]
    return assess_case(
        enriched_case,
        uploaded_files=uploaded_study.filenames,
        supplemental_findings=supplemental_findings,
    )
