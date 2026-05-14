from __future__ import annotations

import argparse
import json
from pathlib import Path

import requests


GDC_CASES_ENDPOINT = "https://api.gdc.cancer.gov/cases"


def fetch_cases(project: str, size: int) -> dict:
    params = {
        "filters": json.dumps(
            {
                "op": "in",
                "content": {
                    "field": "project.project_id",
                    "value": [project],
                },
            }
        ),
        "fields": "case_id,submitter_id,project.project_id,diagnoses.primary_diagnosis,diagnoses.tumor_stage,demographic.gender,demographic.race",
        "format": "JSON",
        "size": size,
    }
    response = requests.get(GDC_CASES_ENDPOINT, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch open GDC case metadata.")
    parser.add_argument("--project", default="TCGA-BRCA")
    parser.add_argument("--size", type=int, default=25)
    parser.add_argument("--out", default="artifacts/gdc_cases.json")
    args = parser.parse_args()

    data = fetch_cases(args.project, args.size)
    output_path = Path(args.out)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
