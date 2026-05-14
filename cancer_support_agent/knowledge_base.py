from __future__ import annotations

from cancer_support_agent.schemas import EvidenceReference


BASE_EVIDENCE = [
    EvidenceReference(
        title="NCI Genomic Data Commons",
        source="National Cancer Institute",
        url="https://gdc.cancer.gov/",
        note="Research source for cancer genomics, clinical, and biospecimen datasets.",
    ),
    EvidenceReference(
        title="The Cancer Imaging Archive",
        source="National Cancer Institute supported archive",
        url="https://www.cancerimagingarchive.net/",
        note="Public cancer imaging collections for research and model development.",
    ),
    EvidenceReference(
        title="NCI Imaging Data Commons",
        source="National Cancer Institute Cancer Research Data Commons",
        url="https://datacommons.cancer.gov/repository/imaging-data-commons",
        note="Cloud-hosted public cancer imaging data and analysis tooling.",
    ),
]


def retrieve_evidence(_: list[str]) -> list[EvidenceReference]:
    """Placeholder for a real retrieval index over vetted sources."""
    return BASE_EVIDENCE
