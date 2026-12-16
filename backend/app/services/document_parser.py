from pathlib import Path
from typing import Tuple
import io

from docx import Document
import pymupdf
from fastapi import HTTPException, UploadFile, status

from app.core.config import get_settings

ALLOWED_EXTENSIONS = {".pdf", ".docx"}


def validate_upload(file: UploadFile, content: bytes) -> str:
    """Validate file extension, size, and magic header bytes."""
    settings = get_settings()
    filename = file.filename or ""
    ext = Path(filename).suffix.lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file format. Please upload a PDF or DOCX resume.",
        )

    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    if len(content) > settings.MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds the {settings.MAX_UPLOAD_SIZE_MB} MB size limit.",
        )

    if ext == ".pdf" and not content.lstrip().startswith(b"%PDF"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid PDF file header. The file may be corrupted or mislabeled.",
        )

    if ext == ".docx" and not content.startswith(b"PK"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid DOCX archive header. Please upload a valid .docx document.",
        )

    return ext.lstrip(".")


def extract_text_from_pdf(content: bytes) -> str:
    """Extract readable text from PDF bytes using PyMuPDF."""
    try:
        with pymupdf.open(stream=content, filetype="pdf") as doc:
            pages = [page.get_text("text") for page in doc]
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Could not parse PDF document. Ensure it is not encrypted or corrupted.",
        ) from exc

    return "\n".join(pages).strip()


def extract_text_from_docx(content: bytes) -> str:
    """Extract paragraphs and table text from DOCX bytes using python-docx."""
    try:
        doc = Document(io.BytesIO(content))
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Could not parse DOCX document. Ensure it is a valid Word file.",
        ) from exc

    lines = [p.text.strip() for p in doc.paragraphs if p.text and p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            row_cells = [cell.text.strip() for cell in row.cells if cell.text and cell.text.strip()]
            if row_cells:
                lines.append(" | ".join(row_cells))

    return "\n".join(lines).strip()


def parse_resume_bytes(file: UploadFile, content: bytes) -> Tuple[str, str]:
    """Validate and extract raw text from an uploaded PDF or DOCX resume."""
    file_type = validate_upload(file, content)
    raw_text = (
        extract_text_from_pdf(content)
        if file_type == "pdf"
        else extract_text_from_docx(content)
    )

    if len(raw_text.strip()) < 20:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                "Very little or no selectable text could be extracted from this document. "
                "If this is a scanned image PDF, please upload a text-based PDF or DOCX."
            ),
        )

    return file_type, raw_text
