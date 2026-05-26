from pydantic import BaseModel, Field


class GradeEssayRequest(BaseModel):
    essay: str = Field(..., min_length=1, description="学生作文正文")
    topic: str = Field(..., min_length=1, description="作文题目/命题")
    grade: str = Field(default="初一", description="年级：初一/初二/初三")
    genre: str = Field(default="记叙文", description="文体：记叙文/议论文/说明文")


class DimensionScore(BaseModel):
    score: float = Field(..., ge=0, le=25)
    comment: str
    suggestion: str


class GradeEssayResponse(BaseModel):
    trace_id: str
    total_score: float = Field(..., ge=0, le=100)
    dimensions: dict[str, DimensionScore]
    overall_comment: str


class ReadingItem(BaseModel):
    type: str
    stem: str
    options: list[str] | None = None
    answer: str
    explanation: str


class GenerateReadingRequest(BaseModel):
    subject: str = Field(default="chinese", description="学科：chinese")
    grade: str = Field(default="初一", description="年级：初一/初二/初三")
    genre: str = Field(default="记叙文", description="文体：记叙文/说明文/议论文")
    theme: str = Field(..., min_length=1, description="主题，如'母爱'、'科技'")
    word_count: int = Field(default=800, ge=400, le=1200, description="阅读材料字数")
    question_count: int = Field(default=4, ge=2, le=6, description="题目数量")


class ReadingPassage(BaseModel):
    title: str
    content: str
    word_count: int


class GenerateReadingResponse(BaseModel):
    trace_id: str
    passage: ReadingPassage
    questions: list[ReadingItem]
