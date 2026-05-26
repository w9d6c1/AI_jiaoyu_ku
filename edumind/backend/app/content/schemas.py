from pydantic import BaseModel, Field


class GenerateQuizRequest(BaseModel):
    subject: str = Field(default="math", description="学科：math / chinese")
    chapter: str = Field(..., min_length=1, description="章节或知识点")
    question_type: str = Field(default="mixed", description="题型：choice / blank / essay / mixed")
    difficulty: str = Field(default="medium", description="难度：easy / medium / hard / mixed")
    tier: str = Field(default="B", description="分层：A（基础）/ B（提高）/ C（拓展）")
    count: int = Field(default=5, ge=1, le=10, description="题目数量 1-10")


class QuestionItem(BaseModel):
    id: int
    type: str
    difficulty: str
    stem: str
    options: list[str] | None = None
    answer: str
    explanation: str


class GenerateQuizResponse(BaseModel):
    trace_id: str
    subject: str
    chapter: str
    tier: str
    questions: list[QuestionItem]


class ReadingPassage(BaseModel):
    title: str
    content: str
    word_count: int


class ReadingQuestion(BaseModel):
    type: str
    stem: str
    options: list[str] | None = None
    answer: str
    explanation: str


class GenerateReadingRequest(BaseModel):
    subject: str = Field(default="chinese", description="学科")
    grade: str = Field(default="初一", description="年级")
    genre: str = Field(default="记叙文", description="文体：记叙文/说明文/议论文")
    theme: str = Field(..., min_length=1, description="主题")
    word_count: int = Field(default=800, ge=400, le=1200)
    question_count: int = Field(default=4, ge=2, le=6)


class GenerateReadingResponse(BaseModel):
    trace_id: str
    passage: ReadingPassage
    questions: list[ReadingQuestion]
