from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import select

from .auth.router import router as auth_router
from .kg.router import router as kg_router
from .tutor.router import router as tutor_router
from .content.router import router as content_router
from .analytics.router import router as analytics_router
from .grading.router import router as grading_router
from .auth.service import hash_password
from .common.database import Base, async_session, engine
from .common.models import Role, User, Class  # noqa: F401 — register models


async def seed():
    async with async_session() as session:
        result = await session.execute(select(User).limit(1))
        if result.scalar_one_or_none():
            return
        session.add_all(
            [
                User(
                    username="admin",
                    password_hash=hash_password("admin123"),
                    role=Role.admin,
                    name="管理员",
                ),
                User(
                    username="teacher1",
                    password_hash=hash_password("pass123"),
                    role=Role.teacher,
                    name="张老师",
                ),
                User(
                    username="student1",
                    password_hash=hash_password("pass123"),
                    role=Role.student,
                    name="李同学",
                ),
            ]
        )
        await session.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await seed()
    yield


app = FastAPI(
    title="EduMind API",
    description="EduMind — AI 智能学习平台后端",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(auth_router)
app.include_router(kg_router)
app.include_router(tutor_router)
app.include_router(content_router)
app.include_router(analytics_router)
app.include_router(grading_router)


@app.get("/health")
async def health():
    return {"status": "ok"}
