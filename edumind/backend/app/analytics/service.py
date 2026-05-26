import json
from collections import defaultdict

from sqlalchemy import select, func as sa_func
from sqlalchemy.ext.asyncio import AsyncSession

from ..common.models import AnswerRecord


async def submit_answer(
    db: AsyncSession,
    user_id: int,
    question_id: str,
    knowledge_tags: list[str],
    is_correct: bool,
    subject: str = "math",
    difficulty: str = "medium",
) -> int:
    record = AnswerRecord(
        user_id=user_id,
        question_id=question_id,
        knowledge_tags=json.dumps(knowledge_tags, ensure_ascii=False),
        is_correct=is_correct,
        subject=subject,
        difficulty=difficulty,
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)
    return record.id


async def get_mastery(
    db: AsyncSession, user_id: int, knowledge_tag: str | None = None
) -> dict:
    query = select(AnswerRecord).where(AnswerRecord.user_id == user_id)
    if knowledge_tag:
        query = query.where(AnswerRecord.knowledge_tags.contains(knowledge_tag))

    result = await db.execute(query.order_by(AnswerRecord.submitted_at.desc()))
    records = result.scalars().all()

    tag_stats: dict[str, dict] = defaultdict(lambda: {"correct": 0, "total": 0})

    for record in records:
        tags = json.loads(record.knowledge_tags) if record.knowledge_tags else []
        for tag in tags:
            tag_stats[tag]["total"] += 1
            if record.is_correct:
                tag_stats[tag]["correct"] += 1

    items = []
    total_correct = 0
    total_count = 0

    for tag, stats in sorted(tag_stats.items()):
        mastery = round(stats["correct"] / stats["total"], 2) if stats["total"] > 0 else 0.0
        items.append({
            "knowledge_tag": tag,
            "correct": stats["correct"],
            "total": stats["total"],
            "mastery": mastery,
        })
        total_correct += stats["correct"]
        total_count += stats["total"]

    overall = round(total_correct / total_count, 2) if total_count > 0 else None

    return {
        "user_id": user_id,
        "items": items,
        "overall_mastery": overall,
    }


async def get_records(
    db: AsyncSession,
    user_id: int,
    is_correct: bool | None = None,
    subject: str | None = None,
    limit: int = 50,
) -> dict:
    query = select(AnswerRecord).where(AnswerRecord.user_id == user_id)
    if is_correct is not None:
        query = query.where(AnswerRecord.is_correct == is_correct)
    if subject:
        query = query.where(AnswerRecord.subject == subject)
    query = query.order_by(AnswerRecord.submitted_at.desc()).limit(limit)

    result = await db.execute(query)
    records = result.scalars().all()

    items = []
    for r in records:
        items.append({
            "id": r.id,
            "question_id": r.question_id,
            "knowledge_tags": json.loads(r.knowledge_tags) if r.knowledge_tags else [],
            "is_correct": r.is_correct,
            "subject": r.subject,
            "difficulty": r.difficulty,
            "submitted_at": r.submitted_at.isoformat() if r.submitted_at else "",
        })

    return {"records": items, "total": len(items)}
