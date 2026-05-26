from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth.deps import get_current_user
from ..common.database import get_db
from ..common.models import User
from .schemas import (
    AnswerRecordsResponse,
    MasteryResponse,
    SubmitAnswerRequest,
    SubmitAnswerResponse,
)
from .service import get_mastery, get_records, submit_answer

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.post("/submit-answer", response_model=SubmitAnswerResponse)
async def submit(
    body: SubmitAnswerRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    record_id = await submit_answer(
        db=db,
        user_id=user.id,
        question_id=body.question_id,
        knowledge_tags=body.knowledge_tags,
        is_correct=body.is_correct,
        subject=body.subject,
        difficulty=body.difficulty,
    )
    return SubmitAnswerResponse(record_id=record_id)


@router.get("/records", response_model=AnswerRecordsResponse)
async def records(
    is_correct: bool | None = None,
    subject: str | None = None,
    limit: int = 50,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await get_records(db, user.id, is_correct, subject, limit)


@router.get("/mastery", response_model=MasteryResponse)
async def mastery(
    knowledge_tag: str | None = Query(default=None),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await get_mastery(db, user.id, knowledge_tag)
