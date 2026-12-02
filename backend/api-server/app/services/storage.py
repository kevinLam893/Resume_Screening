import uuid
from pathlib import Path

from app.core.config import get_settings


def ensure_storage() -> Path:
    settings = get_settings()
    root = Path(settings.storage_dir)
    root.mkdir(parents=True, exist_ok=True)
    (root / "resumes").mkdir(parents=True, exist_ok=True)
    return root


def save_bytes(filename: str, content: bytes) -> str:
    root = ensure_storage()
    safe_name = Path(filename).name
    key = f"{uuid.uuid4().hex}_{safe_name}"
    path = root / "resumes" / key
    path.write_bytes(content)
    return str(path.relative_to(root)).replace("\\", "/")


def resolve_path(relative: str) -> Path:
    root = ensure_storage()
    return root / relative
