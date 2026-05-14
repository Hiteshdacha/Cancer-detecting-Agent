# Cancer-detecting-Agent

This project is a starter clinical decision-support agent for oncology workflows.
It is designed to help clinicians organize patient information, surface possible
cancer-type differentials, list red-flag findings, and point to evidence sources.

It is not a medical device, does not diagnose cancer, and must not recommend
treatment without review by a qualified clinician.

## Why This Shape

Cancer detection needs more than a chatbot. A safe system should combine:

- structured patient intake
- rules for urgent red flags
- retrieval from reviewed medical sources
- model outputs with citations and uncertainty
- audit logs and clinician approval
- validation on representative datasets before real use

## Open Data Sources To Start With

- NCI Genomic Data Commons (GDC): cancer genomic, clinical, and biospecimen data.
  It provides a portal, transfer tool, and API. Some data is open access and some
  requires controlled access.
- The Cancer Imaging Archive (TCIA): public cancer imaging collections, including
  CT, MRI, PET, pathology, annotations, and linked clinical data in some datasets.
- NCI Imaging Data Commons (IDC): cloud-hosted public cancer imaging data from
  sources such as TCIA, TCGA, CPTAC, LIDC, QIN, NLST, and others.

Use the files in `data_sources/` as the canonical project inventory for datasets.

## Project Layout

```text
cancer_support_agent/
  app.py                 FastAPI application entry point
  schemas.py             Patient intake and response models
  safety.py              Medical safety guardrails
  triage.py              First-pass red flag and differential logic
  knowledge_base.py      Evidence retrieval interface
scripts/
  fetch_gdc_metadata.py  Example GDC metadata fetcher
data_sources/
  open_cancer_sources.yaml
tests/
  test_safety.py
```

## Run Locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn cancer_support_agent.app:app --reload
```

Then open:

```text
http://127.0.0.1:8000/docs
```

## Example Request

```json
{
  "age": 61,
  "sex": "female",
  "symptoms": ["unexplained weight loss", "breast lump", "night sweats"],
  "duration_weeks": 8,
  "history": ["mother had breast cancer"],
  "labs": {"hemoglobin_g_dl": 10.4},
  "imaging_summary": "Mammogram report mentions irregular spiculated mass.",
  "pathology_summary": null
}
```

## Development Roadmap

1. Add vetted oncology guideline documents to a retrieval index.
2. Add dataset ingestion for GDC clinical metadata and TCIA/IDC imaging manifests.
3. Train narrow models per modality, such as radiology image classification,
   pathology slide classification, or structured clinical-risk scoring.
4. Validate sensitivity, specificity, calibration, false-negative behavior, and
   subgroup performance.
5. Add clinician feedback, case review, PHI handling, and deployment controls.

## Safety Requirements Before Real Use

- Use de-identified data only unless you have an approved clinical data workflow.
- Do not expose protected health information to third-party APIs without legal,
  compliance, and patient-consent review.
- Keep treatment suggestions limited to "discuss with oncology team" unless a
  licensed clinician approves the content and workflow.
- Validate with clinicians before use in patient care.
