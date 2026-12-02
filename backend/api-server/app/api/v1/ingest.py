from typing import Annotated, Optional

from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_admin
from app.core.response import BusinessException, ok
from app.db.session import get_db
from app.models.ingest import IngestJob
from app.models.user import User
from app.schemas.resume import IngestJobOut, UrlIngestRequest
from app.services.ingest import ingest_upload, ingest_url
from app.workers.email_ingest import sync_mailbox

router = APIRouter(prefix="/ingest", tags=["ingest"])


@router.post("/upload")
async def upload_resume(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
    file: UploadFile = File(...),
):
    content = await file.read()
    if not content:
        raise BusinessException("空文件", code=40020)
    job = await ingest_upload(db, filename=file.filename or "resume.bin", content=content, user_id=user.id)
    return ok(IngestJobOut.model_validate(job, from_attributes=True).model_dump(by_alias=True))


@router.post("/url")
async def ingest_from_url(
    body: UrlIngestRequest,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    job = await ingest_url(
        db,
        url=body.url,
        source_type=body.source_type,
        user_id=user.id,
    )
    return ok(IngestJobOut.model_validate(job, from_attributes=True).model_dump(by_alias=True))


@router.post("/email/sync")
async def email_sync(
    db: Annotated[Session, Depends(get_db)],
    admin: Annotated[User, Depends(require_admin)],
):
    result = await sync_mailbox(db, user_id=admin.id)
    return ok(result)


@router.get("/jobs")
def list_jobs(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100, alias="pageSize"),
    status: Optional[str] = None,
):
    q = db.query(IngestJob)
    if status:
        q = q.filter(IngestJob.status == status)
    total = q.count()
    items = q.order_by(IngestJob.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return ok(
        {
            "items": [IngestJobOut.model_validate(i, from_attributes=True).model_dump(by_alias=True) for i in items],
            "total": total,
            "page": page,
            "pageSize": page_size,
        }
    )


@router.get("/jobs/{job_id}")
def get_job(
    job_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    job = db.get(IngestJob, job_id)
    if not job:
        raise BusinessException("任务不存在", code=40420, http_status=404)
    return ok(IngestJobOut.model_validate(job, from_attributes=True).model_dump(by_alias=True))
