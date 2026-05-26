from fastapi import APIRouter, Depends

from ..auth.deps import get_current_user, require_roles
from ..common.models import Role, User
from .schemas import (
    GenerateQuizRequest,
    GenerateQuizResponse,
    GenerateReadingRequest,
    GenerateReadingResponse,
    QuestionItem,
)
from .service import generate_quiz, generate_reading

router = APIRouter(prefix="/content", tags=["content"])


@router.post("/reading", response_model=GenerateReadingResponse)
async def generate_reading_endpoint(
    body: GenerateReadingRequest,
    user: User = Depends(require_roles(Role.teacher, Role.admin)),
):
    result = await generate_reading(
        grade=body.grade,
        genre=body.genre,
        theme=body.theme,
        word_count=body.word_count,
        question_count=body.question_count,
    )
    return GenerateReadingResponse(
        trace_id=result["trace_id"],
        passage=result["passage"],
        questions=result["questions"],
    )


@router.post("/generate-quiz", response_model=GenerateQuizResponse)
async def generate_quiz_endpoint(
    body: GenerateQuizRequest,
    user: User = Depends(require_roles(Role.teacher, Role.admin)),
):
    result = await generate_quiz(
        subject=body.subject,
        chapter=body.chapter,
        question_type=body.question_type,
        difficulty=body.difficulty,
        tier=body.tier,
        count=body.count,
    )
    return GenerateQuizResponse(
        trace_id=result["trace_id"],
        subject=result["subject"],
        chapter=result["chapter"],
        tier=result["tier"],
        questions=[QuestionItem(**q) for q in result["questions"]],
    )
