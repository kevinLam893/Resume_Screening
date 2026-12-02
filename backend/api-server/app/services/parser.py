import re
from decimal import Decimal
from pathlib import Path
from typing import Any

import fitz
from docx import Document


def extract_text_from_file(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        doc = fitz.open(path)
        try:
            return "\n".join(page.get_text() for page in doc)
        finally:
            doc.close()
    if suffix in {".docx", ".doc"}:
        document = Document(str(path))
        return "\n".join(p.text for p in document.paragraphs)
    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8", errors="ignore")
    # fallback: try as text
    return path.read_text(encoding="utf-8", errors="ignore")


def extract_text_from_bytes(filename: str, content: bytes) -> str:
    tmp = Path("storage") / "_tmp" / filename
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_bytes(content)
    try:
        return extract_text_from_file(tmp)
    finally:
        if tmp.exists():
            tmp.unlink()


def structure_resume(raw_text: str) -> dict[str, Any]:
    text = raw_text or ""
    email_match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
    phone_match = re.search(r"1[3-9]\d{9}", text)
    years = None
    ym = re.search(r"(\d+(?:\.\d+)?)\s*年", text)
    if ym:
        years = Decimal(ym.group(1))

    skill_vocab = [
        "Java", "Python", "Go", "JavaScript", "TypeScript", "Vue", "React", "Spring",
        "MySQL", "PostgreSQL", "Redis", "Kafka", "Docker", "Kubernetes", "Linux",
        "NLP", "LLM", "FastAPI", "Django", "Node.js",
    ]
    found = []
    lower = text.lower()
    for skill in skill_vocab:
        if skill.lower() in lower:
            found.append(skill)

    name = None
    first_line = next((ln.strip() for ln in text.splitlines() if ln.strip()), "")
    if first_line and len(first_line) <= 20 and "@" not in first_line:
        name = first_line

    education = None
    for edu in ["博士", "硕士", "本科", "大专", "MBA"]:
        if edu in text:
            education = edu
            break

    summary = text[:300].strip()
    return {
        "name": name,
        "email": email_match.group(0) if email_match else None,
        "phone": phone_match.group(0) if phone_match else None,
        "years_experience": years,
        "skills": found,
        "education": education,
        "summary": summary,
        "raw_text": text,
    }


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 120) -> list[str]:
    text = re.sub(r"\s+", " ", text or "").strip()
    if not text:
        return []
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start = max(0, end - overlap)
    return chunks
