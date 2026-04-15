from pathlib import Path

from docx import Document
from pypdf import PdfReader


def _read_txt(file_path: Path) -> str:
    for encoding in ("utf-8-sig", "utf-8", "gbk"):
        try:
            return file_path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    return file_path.read_text(encoding="utf-8", errors="ignore")


def _read_pdf(file_path: Path) -> str:
    reader = PdfReader(str(file_path))
    page_text = []
    for page in reader.pages:
        page_text.append(page.extract_text() or "")
    return "\n".join(page_text)


def _read_docx(file_path: Path) -> str:
    doc = Document(str(file_path))
    return "\n".join(paragraph.text for paragraph in doc.paragraphs)


def parse_document(file_path: Path) -> str:
    suffix = file_path.suffix.lower()
    if suffix == ".txt":
        text = _read_txt(file_path)
    elif suffix == ".pdf":
        text = _read_pdf(file_path)
    elif suffix == ".docx":
        text = _read_docx(file_path)
    else:
        raise ValueError("Unsupported file type")

    text = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    if not text:
        raise ValueError("Document text is empty after parsing")
    return text


def save_parsed_text(original_filename: str, text: str, parsed_dir: Path) -> Path:
    parsed_dir.mkdir(parents=True, exist_ok=True)
    parsed_name = f"{Path(original_filename).stem}.parsed.txt"
    parsed_path = parsed_dir / parsed_name
    parsed_path.write_text(text, encoding="utf-8")
    return parsed_path
