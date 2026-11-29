
from pathlib import Path

from docx import Document
from pypdf import PdfReader


def extract_text_from_pdf(pdf_path: str | Path) -> str:
    reader = PdfReader(pdf_path)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def extract_text_from_docx(docx_path: str | Path) -> str:
    document = Document(docx_path)
    text = [paragraph.text for paragraph in document.paragraphs]

    for table in document.tables:
        for row in table.rows:
            text.append(" ".join(cell.text for cell in row.cells))

    return "\n".join(part for part in text if part.strip())


def extract_resume_text(file_path: str | Path) -> str:
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        return extract_text_from_pdf(path)
    if suffix == ".docx":
        return extract_text_from_docx(path)

    raise ValueError(f"Unsupported resume file type: {suffix}")
