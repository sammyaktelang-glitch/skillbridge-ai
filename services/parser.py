"""Document text extraction utilities for resumes and job descriptions."""

from __future__ import annotations

import io
import re
from pathlib import Path
from typing import Optional

from docx import Document
from pypdf import PdfReader
from werkzeug.datastructures import FileStorage

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}
MAX_TEXT_LENGTH = 40_000
MAX_FILE_BYTES = 5 * 1024 * 1024  # 5 MB


class DocumentParseError(ValueError):
    """Raised when an uploaded file cannot be parsed or fails validation."""


def normalize_whitespace(text: str) -> str:
    """Collapse excessive whitespace while preserving readable line breaks."""
    cleaned = text.replace("\r\n", "\n").replace("\r", "\n")
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()[:MAX_TEXT_LENGTH]


def extract_text_from_bytes(filename: str, raw_bytes: bytes) -> str:
    """Extract plain text from PDF, DOCX, TXT, or Markdown file bytes."""
    if not raw_bytes:
        raise DocumentParseError(f"Uploaded file '{filename}' is empty.")

    if len(raw_bytes) > MAX_FILE_BYTES:
        raise DocumentParseError(
            f"File '{filename}' exceeds the 5 MB upload limit."
        )

    ext = Path(filename or "").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))
        raise DocumentParseError(
            f"Unsupported file type '{ext or 'unknown'}'. Allowed: {allowed}."
        )

    if ext in {".txt", ".md"}:
        try:
            text = raw_bytes.decode("utf-8")
        except UnicodeDecodeError:
            text = raw_bytes.decode("latin-1", errors="ignore")
        result = normalize_whitespace(text)
        if not result:
            raise DocumentParseError(f"File '{filename}' contains no readable text.")
        return result

    if ext == ".pdf":
        try:
            reader = PdfReader(io.BytesIO(raw_bytes))
            pages = [(page.extract_text() or "") for page in reader.pages]
        except Exception as exc:  # pragma: no cover - defensive PDF handling
            raise DocumentParseError(
                f"Could not read PDF '{filename}'. Ensure it is not password-protected or corrupted."
            ) from exc

        result = normalize_whitespace("\n\n".join(pages))
        if not result:
            raise DocumentParseError(
                f"No selectable text found in '{filename}'. If it is a scanned image PDF, please paste the text directly."
            )
        return result

    # .docx
    try:
        doc = Document(io.BytesIO(raw_bytes))
        blocks = [p.text for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(
                    cell.text.strip() for cell in row.cells if cell.text.strip()
                )
                if row_text:
                    blocks.append(row_text)
    except Exception as exc:  # pragma: no cover - defensive DOCX handling
        raise DocumentParseError(
            f"Could not read DOCX '{filename}'. Ensure it is a valid Word document."
        ) from exc

    result = normalize_whitespace("\n".join(blocks))
    if not result:
        raise DocumentParseError(f"File '{filename}' contains no readable text.")
    return result


def resolve_input_text(
    pasted_text: Optional[str],
    uploaded_file: Optional[FileStorage],
    field_label: str,
) -> str:
    """Resolve input from either an uploaded file or pasted text."""
    if uploaded_file and uploaded_file.filename:
        raw_bytes = uploaded_file.read()
        return extract_text_from_bytes(uploaded_file.filename, raw_bytes)

    cleaned = normalize_whitespace(pasted_text or "")
    if len(cleaned) < 25:
        raise DocumentParseError(
            f"Please provide a valid {field_label} (at least 25 characters or upload a PDF/DOCX/TXT file)."
        )
    return cleaned
