from pydantic import BaseModel, Field


class SubmitAnswerRequest(BaseModel):
    question_id: str = Field(..., min_length=1)
    knowledge_tags: list[str] = Field(default_factory=list)
    is_correct: bool
    subject: str = "math"
    difficulty: str = "medium"


class SubmitAnswerResponse(BaseModel):
    record_id: int
    message: str = "ok"


class MasteryItem(BaseModel):
    knowledge_tag: str
    correct: int
    total: int
    mastery: float


class MasteryResponse(BaseModel):
    user_id: int
    items: list[MasteryItem]
    overall_mastery: float | None = None


class AnswerRecordItem(BaseModel):
    id: int
    question_id: str
    knowledge_tags: list[str]
    is_correct: bool
    subject: str
    difficulty: str
    submitted_at: str


class AnswerRecordsResponse(BaseModel):
    records: list[AnswerRecordItem]
    total: int
