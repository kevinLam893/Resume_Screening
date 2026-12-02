from pathlib import Path
from typing import Optional

from sqlalchemy.orm import Session

from app.adapters.collectors import get_collector
from app.adapters.embedding import EmbeddingAdapter
from app.core.config import get_settings
from app.core.response import BusinessException
from app.models.ingest import IngestJob
from app.models.resume import Resume, ResumeChunk
from app.services.parser import chunk_text, extract_text_from_file, structure_resume
from app.services import storage as storage_service


async def index_resume(db: Session, resume: Resume, *, force_reparse: bool = False) -> None:
    settings = get_settings()
    resume.status = "parsing"
    db.commit()
    try:
        # Prefer original file so layout-aware PDF extraction can refresh bad parses.
        raw = ""
        if resume.storage_path:
            try:
                raw = extract_text_from_file(storage_service.resolve_path(resume.storage_path))
            except Exception:
                raw = ""
        if not raw:
            raw = resume.raw_text or ""
        structured = structure_resume(raw)
        # On reindex/force, overwrite structured fields; otherwise fill blanks only.
        if force_reparse or not resume.name or resume.name in {"基本信息", "个人信息", "项目经验"}:
            resume.name = structured.get("name") or resume.name
        else:
            resume.name = resume.name or structured.get("name")
        resume.email = structured.get("email") or resume.email
        resume.phone = structured.get("phone") or resume.phone
        resume.years_experience = structured.get("years_experience")
        resume.skills = structured.get("skills") or []
        resume.education = structured.get("education")
        resume.summary = structured.get("summary")
        resume.raw_text = structured.get("raw_text") or raw

        chunks = chunk_text(resume.raw_text or "", settings.chunk_size, settings.chunk_overlap)
        embedder = EmbeddingAdapter()
        vectors = await embedder.embed(chunks) if chunks else []

        db.query(ResumeChunk).filter(ResumeChunk.resume_id == resume.id).delete()
        for idx, (content, vector) in enumerate(zip(chunks, vectors)):
            db.add(
                ResumeChunk(
                    resume_id=resume.id,
                    chunk_index=idx,
                    content=content,
                    embedding=vector,
                )
            )
        resume.status = "indexed"
        resume.parse_error = None
        db.commit()
    except Exception as exc:
        resume.status = "failed"
        resume.parse_error = str(exc)
        db.commit()
        raise


def _append_log(job: IngestJob, line: str) -> None:
    job.logs = (job.logs or "") + line + "\n"


async def ingest_upload(
    db: Session,
    *,
    filename: str,
    content: bytes,
    user_id: int,
) -> IngestJob:
    job = IngestJob(
        source="upload",
        status="running",
        payload={"filename": filename},
        created_by=user_id,
        logs="",
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    try:
        rel = storage_service.save_bytes(filename, content)
        _append_log(job, f"saved:{rel}")
        path = storage_service.resolve_path(rel)
        raw = extract_text_from_file(path)
        resume = Resume(
            source="upload",
            original_filename=filename,
            storage_path=rel,
            raw_text=raw,
            status="pending",
            created_by=user_id,
            skills=[],
            tags=[],
        )
        db.add(resume)
        db.flush()
        job.resume_id = resume.id
        db.commit()
        await index_resume(db, resume)
        job.status = "success"
        _append_log(job, "indexed")
        db.commit()
        db.refresh(job)
        return job
    except Exception as exc:
        job.status = "failed"
        job.error_message = str(exc)
        _append_log(job, f"error:{exc}")
        db.commit()
        db.refresh(job)
        return job


async def ingest_url(
    db: Session,
    *,
    url: str,
    source_type: str,
    user_id: int,
) -> IngestJob:
    job = IngestJob(
        source="url",
        status="running",
        payload={"url": url, "sourceType": source_type},
        created_by=user_id,
        logs="",
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    collector = get_collector(source_type)
    result = await collector.collect(url)
    _append_log(job, f"collect_success={result.success} degraded={result.degraded} err={result.error}")

    try:
        if result.success and result.text.strip():
            filename = f"{source_type}_{job.id}.txt"
            rel = storage_service.save_bytes(filename, result.text.encode("utf-8"))
            resume = Resume(
                source="url",
                source_url=url,
                original_filename=filename,
                storage_path=rel,
                raw_text=result.text,
                status="pending",
                created_by=user_id,
                name=result.title[:120] if result.title else None,
                skills=[],
                tags=[source_type],
            )
            db.add(resume)
            db.flush()
            job.resume_id = resume.id
            db.commit()
            await index_resume(db, resume)
            job.status = "success"
            _append_log(job, "indexed")
        else:
            # 降级：仅保存 URL，供人工补录
            resume = Resume(
                source="url",
                source_url=url,
                status="failed",
                parse_error=result.error or "collect_failed",
                created_by=user_id,
                notes="URL 抓取失败，已降级保存链接，请人工补录。",
                skills=[],
                tags=[source_type, "degraded"],
            )
            db.add(resume)
            db.flush()
            job.resume_id = resume.id
            job.status = "failed"
            job.error_message = result.error or "collect_failed"
            _append_log(job, "degraded_saved_url_only")
        db.commit()
        db.refresh(job)
        return job
    except Exception as exc:
        job.status = "failed"
        job.error_message = str(exc)
        _append_log(job, f"error:{exc}")
        db.commit()
        db.refresh(job)
        return job


async def ingest_text_attachment(
    db: Session,
    *,
    filename: str,
    content: bytes,
    message_id: str,
    user_id: Optional[int],
) -> IngestJob:
    existing = (
        db.query(Resume)
        .filter(Resume.email_message_id == message_id, Resume.original_filename == filename)
        .first()
    )
    if existing:
        raise BusinessException("附件已入库（幂等）", code=40901, http_status=409)

    job = IngestJob(
        source="email",
        status="running",
        payload={"filename": filename, "messageId": message_id},
        created_by=user_id,
        logs="",
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    try:
        rel = storage_service.save_bytes(filename, content)
        path = storage_service.resolve_path(rel)
        raw = extract_text_from_file(path)
        resume = Resume(
            source="email",
            email_message_id=message_id,
            original_filename=filename,
            storage_path=rel,
            raw_text=raw,
            status="pending",
            created_by=user_id,
            skills=[],
            tags=["email"],
        )
        db.add(resume)
        db.flush()
        job.resume_id = resume.id
        db.commit()
        await index_resume(db, resume)
        job.status = "success"
        _append_log(job, "indexed")
        db.commit()
        db.refresh(job)
        return job
    except Exception as exc:
        job.status = "failed"
        job.error_message = str(exc)
        _append_log(job, f"error:{exc}")
        db.commit()
        db.refresh(job)
        return job
