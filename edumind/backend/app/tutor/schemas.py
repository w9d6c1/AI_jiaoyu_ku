from pydantic import BaseModel


from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, description="学生提出的问题")
    subject: str = Field(default="math", description="学科：math / chinese")
    session_id: str | None = Field(default=None, description="对话会话 ID，用于多轮上下文")


class AskResponse(BaseModel):
    trace_id: str
    reply: str
    hint_topic: str | None = None
    session_id: str | None = None
