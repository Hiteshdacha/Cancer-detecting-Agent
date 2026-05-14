from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


Sex = Literal["female", "male", "intersex", "unknown"]


class PatientCase(BaseModel):
    age: int = Field(..., ge=0, le=120)
    sex: Sex = "unknown"
    symptoms: list[str] = Field(default_factory=list)
    duration_weeks: int | None = Field(default=None, ge=0, le=520)
    history: list[str] = Field(default_factory=list)
    labs: dict[str, float | int | str] = Field(default_factory=dict)
    imaging_summary: str | None = None
    pathology_summary: str | None = None


class EvidenceReference(BaseModel):
    title: str
    source: str
    url: str
    note: str


class AgentAssessment(BaseModel):
    safety_notice: str
    urgent_flags: list[str]
    possible_cancer_types: list[str]
    suggested_next_steps: list[str]
    evidence: list[EvidenceReference]
    uncertainty: str
    uploaded_files: list[str] = Field(default_factory=list)
    extracted_findings: list[str] = Field(default_factory=list)
