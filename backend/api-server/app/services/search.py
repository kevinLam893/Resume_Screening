from typing import Any

from sqlalchemy import String, cast, func, select
from sqlalchemy.orm import Session

from app.adapters.embedding import EmbeddingAdapter
from app.adapters.llm import LLMAdapter
from app.models.resume import Resume, ResumeChunk


def normalize_criteria(filters: dict[str, Any]) -> dict[str, Any]:
    return {
        "yearsMin": filters.get("years_min"),
        "skills": list(filters.get("skills") or []),
        "education": filters.get("education"),
        "keywords": list(filters.get("keywords") or []),
        "semanticQuery": filters.get("semantic_query") or "",
    }


def _build_fit_flags(resume: Resume, filters: dict[str, Any]) -> tuple[list[str], list[str]]:
    hits: list[str] = []
    misses: list[str] = []

    years_min = filters.get("years_min")
    if years_min is not None:
        years = float(resume.years_experience) if resume.years_experience is not None else None
        if years is not None and years >= float(years_min):
            hits.append(f"年限 {years:g} 年")
        else:
            misses.append(f"年限未达 {years_min} 年")

    skills_blob = " ".join(map(str, resume.skills or [])).lower()
    text_blob = f"{resume.summary or ''} {resume.raw_text or ''}".lower()

    for skill in filters.get("skills") or []:
        key = str(skill).lower()
        if key and (key in skills_blob or key in text_blob):
            hits.append(str(skill))
        else:
            misses.append(f"缺 {skill}")

    education = filters.get("education")
    if education:
        edu = (resume.education or "").lower()
        if education.lower() in edu:
            hits.append(f"学历 {resume.education}")
        else:
            misses.append(f"学历未匹配 {education}")

    for kw in filters.get("keywords") or []:
        key = str(kw).lower()
        if not key:
            continue
        if key in skills_blob or key in text_blob or key in (resume.name or "").lower():
            hits.append(str(kw))
        else:
            misses.append(f"{kw} 证据弱")

    return hits, misses


def _shorten(text: str, limit: int = 88) -> str:
    clean = " ".join(str(text or "").split())
    if len(clean) > limit:
        return clean[:limit] + "…"
    return clean


def _build_highlights(resume: Resume, hits: list[str], misses: list[str], snippet: str | None) -> list[str]:
    """Prefer readable '亮点' bullets over raw contact/header noise."""
    highlights: list[str] = []
    if hits:
        highlights.append("硬条件命中：" + "、".join(hits[:4]))

    summary = _shorten(resume.summary or "", 96)
    if summary:
        # Prefer project/experience looking summary over pure contact header when possible
        highlights.append(f"亮点：{summary}")

    if snippet:
        clean = _shorten(snippet, 90)
        # Skip snippet if它几乎只是联系方式头且已有摘要
        contactish = any(k in clean for k in ("手机", "邮箱", "@", "电话"))
        if clean and not (contactish and summary):
            highlights.append(f"相关片段：{clean}")

    if misses:
        highlights.append("待核对：" + "、".join(misses[:3]))
    return highlights[:4]


def _match_payload(
    resume: Resume,
    *,
    score: float,
    rank: int,
    filters: dict[str, Any],
    snippet: str | None = None,
    reason_fallback: str = "语义相关",
) -> dict[str, Any]:
    hits, misses = _build_fit_flags(resume, filters)
    reason_bits = []
    years_min = filters.get("years_min")
    if years_min is not None and resume.years_experience is not None:
        reason_bits.append(f"年限约 {resume.years_experience}")
    if resume.skills:
        reason_bits.append("技能: " + ", ".join(map(str, resume.skills[:6])))
    return {
        "id": resume.id,
        "resumeId": resume.id,
        "name": resume.name,
        "yearsExperience": float(resume.years_experience) if resume.years_experience is not None else None,
        "skills": resume.skills or [],
        "summary": resume.summary,
        "score": round(score, 4),
        "rank": rank,
        "reason": "；".join(reason_bits) or reason_fallback,
        "hits": hits,
        "misses": misses,
        "highlights": _build_highlights(resume, hits, misses, snippet),
    }


def _rerank_matches(matches: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """硬条件命中优先，其次少未命中，再比语义分，最后年限。"""

    def key(m: dict[str, Any]) -> tuple:
        hits = len(m.get("hits") or [])
        misses = len(m.get("misses") or [])
        score = float(m.get("score") or 0)
        years = float(m.get("yearsExperience") or 0)
        return (-hits, misses, -score, -years)

    ordered = sorted(matches, key=key)
    for idx, item in enumerate(ordered, start=1):
        item["rank"] = idx
    return ordered


def build_follow_ups(filters: dict[str, Any], matches: list[dict[str, Any]]) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    years = filters.get("years_min")
    skills = [str(s) for s in (filters.get("skills") or []) if s]
    keywords = [str(k) for k in (filters.get("keywords") or []) if k]

    if years is not None:
        relaxed = max(1, int(float(years)) - 2)
        items.append(
            {
                "label": f"放宽到 {relaxed} 年",
                "text": f"放宽年限到 {relaxed} 年以上" + (f" {' '.join(skills[:2])}" if skills else ""),
            }
        )

    if skills:
        items.append(
            {
                "label": f"只要有 {skills[0]}",
                "text": f"只要主技能是 {skills[0]} 的候选人",
            }
        )
        if len(skills) > 1:
            items.append(
                {
                    "label": f"排除非 {skills[0]}",
                    "text": f"排除非 {skills[0]} 主栈，保留 {skills[0]} 相关简历",
                }
            )

    if keywords:
        items.append(
            {
                "label": f"强化「{keywords[0]}」",
                "text": f"在现有条件上更强调{keywords[0]}经验",
            }
        )

    if matches:
        items.append({"label": "只要 Top 2", "text": "只要匹配分最高的前 2 名"})
    else:
        items.append({"label": "放宽全部条件", "text": "放宽条件，找语义相关的候选人"})

    # de-dupe by label
    seen: set[str] = set()
    unique: list[dict[str, str]] = []
    for item in items:
        if item["label"] in seen:
            continue
        seen.add(item["label"])
        unique.append(item)
    return unique[:4]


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
    distance = ResumeChunk.embedding.cosine_distance(query_vec)

    if candidate_ids:
        best_chunk = (
            select(
                ResumeChunk.resume_id.label("resume_id"),
                ResumeChunk.content.label("content"),
                distance.label("dist"),
            )
            .where(ResumeChunk.resume_id.in_(candidate_ids))
            .distinct(ResumeChunk.resume_id)
            .order_by(ResumeChunk.resume_id, distance)
        ).subquery()
        stmt = select(best_chunk.c.resume_id, best_chunk.c.content, best_chunk.c.dist).order_by(best_chunk.c.dist).limit(limit)
        rows = db.execute(stmt).all()
        resume_map = {r.id: r for r in candidates}
        for idx, (resume_id, content, dist) in enumerate(rows, start=1):
            resume = resume_map.get(resume_id)
            if not resume:
                continue
            score = 1.0 / (1.0 + float(dist or 0))
            scored.append(
                _match_payload(
                    resume,
                    score=score,
                    rank=idx,
                    filters=filters,
                    snippet=content,
                )
            )
    else:
        # 无结构化候选时，直接全局向量检索
        best_chunk = (
            select(
                ResumeChunk.resume_id.label("resume_id"),
                ResumeChunk.content.label("content"),
                distance.label("dist"),
            )
            .distinct(ResumeChunk.resume_id)
            .order_by(ResumeChunk.resume_id, distance)
        ).subquery()
        stmt = select(best_chunk.c.resume_id, best_chunk.c.content, best_chunk.c.dist).order_by(best_chunk.c.dist).limit(limit)
        rows = db.execute(stmt).all()
        for idx, (resume_id, content, dist) in enumerate(rows, start=1):
            resume = db.get(Resume, resume_id)
            if not resume or resume.status != "indexed":
                continue
            scored.append(
                _match_payload(
                    resume,
                    score=1.0 / (1.0 + float(dist or 0)),
                    rank=idx,
                    filters=filters,
                    snippet=content,
                    reason_fallback="语义相关",
                )
            )

    return _rerank_matches(scored)[:limit], filters
