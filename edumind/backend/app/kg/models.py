from pydantic import BaseModel


class KnowledgePoint(BaseModel):
    name: str
    content: str | None = None


class Module(BaseModel):
    name: str
    knowledge_points: list[KnowledgePoint] = []
    content: str | None = None


class Topic(BaseModel):
    name: str
    modules: list[Module]


class TopicSummary(BaseModel):
    topic: str
    module_count: int
    modules: list[dict]


class SearchResult(BaseModel):
    topic: str
    module: str | None = None
    knowledge_point: str | None = None
    content: str | None = None
