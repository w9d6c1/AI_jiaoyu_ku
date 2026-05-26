from fastapi import APIRouter

from .schemas import AskRequest, AskResponse
from .service import ask_tutor

router = APIRouter(prefix="/tutor", tags=["tutor"])


@router.post("/ask", response_model=AskResponse)
async def ask(body: AskRequest):
    result = await ask_tutor(
        question=body.question,
        subject=body.subject,
        session_id=body.session_id,
    )
    return AskResponse(
        trace_id=result["trace_id"],
        reply=result["reply"],
        hint_topic=result["hint_topic"],
        session_id=result.get("session_id"),
    )
