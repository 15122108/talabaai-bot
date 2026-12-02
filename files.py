"""Fayllardan matn ajratib olish."""
import io
import logging

log = logging.getLogger(__name__)

MAX_TEXT_CHARS = 30000


def extract_text(filename: str, data: bytes, max_chars: int | None = MAX_TEXT_CHARS) -> str:
    name = (filename or "").lower()
    if name.endswith(".pdf"):
        text = _from_pdf(data)
    elif name.endswith(".docx"):
        text = _from_docx(data)
    elif name.endswith((".txt", ".md", ".csv")):
        text = _from_txt(data)
    else:
        raise ValueError("unsupported")

    text = text.strip()
    limit = MAX_TEXT_CHARS if max_chars is None else max_chars
    if len(text) > limit:
        text = text[:limit] + "\n\n[... matn qisqartirildi ...]"
    return text


def _from_pdf(data: bytes) -> str:
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(data))
    pages = []
    for page in reader.pages:
        try:
            pages.append(page.extract_text() or "")
        except Exception:
            log.warning("PDF page extraction failed", exc_info=True)
    return "\n".join(pages)


def _from_docx(data: bytes) -> str:
    from docx import Document

    document = Document(io.BytesIO(data))
    parts = [p.text for p in document.paragraphs if p.text.strip()]
    for table in document.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if cells:
                parts.append(" | ".join(cells))
    return "\n".join(parts)


def _from_txt(data: bytes) -> str:
    for encoding in ("utf-8", "utf-16", "cp1251"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")
