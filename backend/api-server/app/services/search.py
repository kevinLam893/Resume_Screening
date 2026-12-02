from typing import Any

from sqlalchemy import String, cast, func, select
from sqlalchemy.orm import Session

from app.adapters.embedding import EmbeddingAdapter
from app.adapters.llm import LLMAdapter
from app.models.resume import Resume, ResumeChunk


async def hybrid_search(db: Session, query: str, limit: int = 8) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    llm = LLMAdapter()
    filters = await llm.extract_filters(query)

    q = db.query(Resume).filter(Resume.status == "indexed")
    years_min = filters.get("years_min")
    if years_min is not None:
        q = q.filter(Resume.years_experience >= years_min)
    skills = filters.get("skills") or []
    for skill in skills:
        q = q.filter(cast(Resume.skills, String).ilike(f"%{skill}%"))
    education = filters.get("education")
    if education:
        q = q.filter(Resume.education.ilike(f"%{education}%"))

    candidates = q.order_by(Resume.updated_at.desc()).limit(50).all()
    candidate_ids = [c.id for c in candidates]

    semantic_query = filters.get("semantic_query") or query
    embedder = EmbeddingAdapter()
    query_vec = (await embedder.embed([semantic_query]))[0]

    scored: list[dict[str, Any]] = []
    if candidate_ids:
        # Cosine distance with pgvector: embedding <=> query
        distance = ResumeChunk.embedding.cosine_distance(query_vec)
        stmt = (
            select(
                ResumeChunk.resume_id,
                func.min(distance).label("dist"),
            )
            .where(ResumeChunk.resume_id.in_(candidate_ids))
            .group_by(ResumeChunk.resume_id)
            .order_by("dist")
            .limit(limit)
        )
        rows = db.execute(stmt).all()
        resume_map = {r.id: r for r in candidates}
        for resume_id, dist in rows:
            resume = resume_map.get(resume_id)
            if not resume:
                continue
            score = 1.0 / (1.0 + float(dist or 0))
            reason_bits = []
            if years_min is not None and resume.years_experience is not None:
                reason_bits.append(f"年限约 {resume.years_experience}")
            if resume.skills:
                reason_bits.append("技能: " + ", ".join(map(str, resume.skills[:6])))
            scored.append(
                {
                    "id": resume.id,
                    "resumeId": resume.id,
                    "name": resume.name,
                    "yearsExperience": float(resume.years_experience) if resume.years_experience is not None else None,
                    "skills": resume.skills or [],
                    "summary": resume.summary,
                    "score": round(score, 4),
                    "reason": "；".join(reason_bits) or "语义相关",
                }
            )
    else:
        # 无结构化候选时，直接全局向量检索
        distance = ResumeChunk.embedding.cosine_distance(query_vec)
        stmt = (
            select(ResumeChunk.resume_id, func.min(distance).label("dist"))
            .group_by(ResumeChunk.resume_id)
            .order_by("dist")
            .limit(limit)
        )
        rows = db.execute(stmt).all()
        for resume_id, dist in rows:
            resume = db.get(Resume, resume_id)
            if not resume or resume.status != "indexed":
                continue
            scored.append(
                {
                    "id": resume.id,
                    "resumeId": resume.id,
                    "name": resume.name,
                    "yearsExperience": float(resume.years_experience) if resume.years_experience is not None else None,
                    "skills": resume.skills or [],
                    "summary": resume.summary,
                    "score": round(1.0 / (1.0 + float(dist or 0)), 4),
                    "reason": "语义相关",
                }
            )

    return scored[:limit], filters
