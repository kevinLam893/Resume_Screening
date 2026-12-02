from typing import Annotated, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import String, cast
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.response import BusinessException, ok
from app.db.session import get_db
from app.models.resume import Resume
from app.models.user import User
from app.schemas.resume import ResumeOut, ResumeUpdate
from app.services.ingest import index_resume

router = APIRouter(prefix="/resumes", tags=["resumes"])


@router.get("")
def list_resumes(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100, alias="pageSize"),
    status: Optional[str] = None,
    source: Optional[str] = None,
    skill: Optional[str] = None,
    keyword: Optional[str] = None,
    years_min: Optional[float] = Query(None, alias="yearsMin"),
):
    q = db.query(Resume)
    if status:
        q = q.filter(Resume.status == status)
    if source:
        q = q.filter(Resume.source == source)
    if skill:
        q = q.filter(cast(Resume.skills, String).ilike(f"%{skill}%"))
    if years_min is not None:
        q = q.filter(Resume.years_experience >= years_min)
    if keyword:
        like = f"%{keyword}%"
        q = q.filter(
            (Resume.name.ilike(like))
            | (Resume.summary.ilike(like))
            | (Resume.raw_text.ilike(like))
        )
    total = q.count()
    items = q.order_by(Resume.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return ok(
        {
            "items": [ResumeOut.model_validate(i, from_attributes=True).model_dump(by_alias=True) for i in items],
            "total": total,
            "page": page,
            "pageSize": page_size,
        }
    )


@router.get("/{resume_id}")
def get_resume(
    resume_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    resume = db.get(Resume, resume_id)
    if not resume:
        raise BusinessException("简历不存在", code=40410, http_status=404)
    return ok(ResumeOut.model_validate(resume, from_attributes=True).model_dump(by_alias=True))


@router.patch("/{resume_id}")
def update_resume(
    resume_id: int,
    body: ResumeUpdate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    resume = db.get(Resume, resume_id)
    if not resume:
        raise BusinessException("简历不存在", code=40410, http_status=404)
    data = body.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(resume, k, v)
    db.commit()
    db.refresh(resume)
    return ok(ResumeOut.model_validate(resume, from_attributes=True).model_dump(by_alias=True))


@router.delete("/{resume_id}")
def delete_resume(
    resume_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    resume = db.get(Resume, resume_id)
    if not resume:
        raise BusinessException("简历不存在", code=40410, http_status=404)
    db.delete(resume)
    db.commit()
    return ok({"deleted": True})


@router.post("/{resume_id}/reindex")
async def reindex_resume(
    resume_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    resume = db.get(Resume, resume_id)
    if not resume:
        raise BusinessException("简历不存在", code=40410, http_status=404)
    await index_resume(db, resume, force_reparse=True)
    db.refresh(resume)
    return ok(ResumeOut.model_validate(resume, from_attributes=True).model_dump(by_alias=True))
