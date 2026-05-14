from __future__ import annotations

from dataclasses import dataclass

from fastapi import UploadFile


TEXT_EXTENSIONS = {".txt", ".csv", ".json", ".md"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff", ".dicom", ".dcm"}
REPORT_EXTENSIONS = {".pdf", ".doc", ".docx", ".rtf"}


@dataclass(frozen=True)
class UploadedStudy:
    filenames: list[str]
    extracted_text: str
    image_notes: list[str]
    report_notes: list[str]


def _extension(filename: str) -> str:
    if "." not in filename:
        return ""
    return f".{filename.rsplit('.', 1)[-1].lower()}"


async def summarize_uploads(files: list[UploadFile]) -> UploadedStudy:
    filenames: list[str] = []
    text_chunks: list[str] = []
    image_notes: list[str] = []
    report_notes: list[str] = []

    for uploaded_file in files:
        filename = uploaded_file.filename or "unnamed file"
        filenames.append(filename)
        extension = _extension(filename)
        content = await uploaded_file.read()

        if extension in TEXT_EXTENSIONS:
            text_chunks.append(content[:100_000].decode("utf-8", errors="ignore"))
        elif extension in IMAGE_EXTENSIONS:
            image_notes.append(
                f"{filename}: image received. This prototype does not perform diagnostic pixel interpretation yet."
            )
        elif extension in REPORT_EXTENSIONS:
            report_notes.append(
                f"{filename}: report document received. Add text extraction/OCR before using this file type for analysis."
            )
        else:
            report_notes.append(f"{filename}: unsupported file type received.")

    return UploadedStudy(
        filenames=filenames,
        extracted_text="\n\n".join(chunk for chunk in text_chunks if chunk.strip()),
        image_notes=image_notes,
        report_notes=report_notes,
    )

