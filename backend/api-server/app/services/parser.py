import re
from decimal import Decimal
from pathlib import Path
from typing import Any

import fitz
from docx import Document

_SECTION_HEADERS = {
    "基本信息",
    "个人信息",
    "个人背景",
    "项目经验",
    "工作经历",
    "工作经验",
    "教育背景",
    "教育经历",
    "专业技能",
    "技能",
    "自我评价",
    "求职意向",
    "联系方式",
    "主要职责",
    "技术要点",
    "项目介绍",
    "项目角色",
}


def _extract_pdf_text(path: Path) -> str:
    """Extract PDF text in visual reading order (top-to-bottom, left-to-right)."""
    doc = fitz.open(path)
    try:
        pages: list[str] = []
        for page in doc:
            spans: list[tuple[float, float, str]] = []
            data = page.get_text("dict")
            for block in data.get("blocks", []):
                if block.get("type") != 0:
                    continue
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        text = (span.get("text") or "").strip()
                        if not text:
                            continue
                        x0, y0, _, _ = span["bbox"]
                        spans.append((round(y0, 1), round(x0, 1), text))
            if not spans:
                pages.append(page.get_text() or "")
                continue
            spans.sort(key=lambda item: (item[0], item[1]))
            # Merge spans on roughly the same row
            lines: list[str] = []
            current_y = None
            buf: list[str] = []
            for y, _x, text in spans:
                if current_y is None or abs(y - current_y) <= 2.0:
                    current_y = y if current_y is None else current_y
                    buf.append(text)
                else:
                    lines.append("".join(buf).strip())
                    buf = [text]
                    current_y = y
            if buf:
                lines.append("".join(buf).strip())
            pages.append("\n".join(ln for ln in lines if ln))
        return "\n".join(pages)
    finally:
        doc.close()


def extract_text_from_file(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return _extract_pdf_text(path)
    if suffix in {".docx", ".doc"}:
        document = Document(str(path))
        return "\n".join(p.text for p in document.paragraphs)
    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8", errors="ignore")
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


def _is_plausible_name(value: str) -> bool:
    value = (value or "").strip()
    if not value or len(value) > 30 or "@" in value:
        return False
    if value in _SECTION_HEADERS:
        return False
    if re.fullmatch(r"项目\s*\d+.*", value):
        return False
    if re.search(r"(工程师|经理|开发|测试|运维|经验|职责|介绍|要点)", value):
        return False
    # Chinese name 2-4 chars, optionally with English alias
    if re.fullmatch(r"[\u4e00-\u9fff]{2,4}", value):
        return True
    if re.fullmatch(r"[\u4e00-\u9fff]{2,4}\s*/\s*[A-Za-z][A-Za-z .'-]{1,40}", value):
        return True
    if re.fullmatch(r"[A-Z][a-z]+(?:\s+[A-Z][a-z.]+){0,3}", value):
        return True
    return False


def _extract_name(text: str) -> str | None:
    # Explicit label first
    labeled = re.search(
        r"(?:姓名|名字|Name)\s*[:：]\s*([^\n，,；;]{2,40})",
        text,
        flags=re.IGNORECASE,
    )
    if labeled:
        candidate = labeled.group(1).strip()
        # Prefer Chinese part before slash
        if "/" in candidate:
            left = candidate.split("/", 1)[0].strip()
            if _is_plausible_name(left):
                return left
        if _is_plausible_name(candidate):
            return candidate.split()[0] if " " in candidate and re.search(r"[\u4e00-\u9fff]", candidate) else candidate

    for ln in text.splitlines():
        line = ln.strip()
        if not line:
            continue
        if _is_plausible_name(line):
            if "/" in line:
                return line.split("/", 1)[0].strip()
            return line
        # Line like "林凯 / Kevin K Lin" already handled by plausible
    return None


def structure_resume(raw_text: str) -> dict[str, Any]:
    text = raw_text or ""
    email_match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
    phone_match = re.search(r"1[3-9]\d{9}", text)

    years = None
    # Prefer "X年经验" over accidental digits from project titles
    ym = re.search(r"(\d+(?:\.\d+)?)\s*年(?:以上)?(?:工作)?经验", text)
    if not ym:
        ym = re.search(r"(\d+(?:\.\d+)?)\s*年", text)
    if ym:
        years = Decimal(ym.group(1))

    skill_vocab = [
        "Java", "Python", "Go", "JavaScript", "TypeScript", "Vue", "React", "Spring",
        "MySQL", "PostgreSQL", "Redis", "Kafka", "Docker", "Kubernetes", "Linux",
        "NLP", "LLM", "FastAPI", "Django", "Node.js", "Azure", "AWS",
    ]
    found = []
    lower = text.lower()
    for skill in skill_vocab:
        if skill.lower() in lower:
            found.append(skill)

    name = _extract_name(text)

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
