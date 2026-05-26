from fastapi import APIRouter, Depends

from ..auth.deps import get_current_user, require_roles
from ..common.models import Role, User
from .schemas import GradeEssayRequest, GradeEssayResponse
from .service import grade_essay

router = APIRouter(prefix="/grading", tags=["grading"])


@router.post("/essay", response_model=GradeEssayResponse)
async def grade_essay_endpoint(
    body: GradeEssayRequest,
    user: User = Depends(require_roles(Role.teacher, Role.admin, Role.student)),
):
    result = await grade_essay(
        essay=body.essay,
        topic=body.topic,
        grade=body.grade,
        genre=body.genre,
    )
    return GradeEssayResponse(
        trace_id=result["trace_id"],
        total_score=result["total_score"],
        dimensions=result["dimensions"],
        overall_comment=result["overall_comment"],
    )
