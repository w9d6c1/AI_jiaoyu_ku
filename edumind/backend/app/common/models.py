import enum
from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Table,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Role(str, enum.Enum):
    teacher = "teacher"
    student = "student"
    admin = "admin"


user_class = Table(
    "user_class",
    Base.metadata,
    Column("user_id", ForeignKey("users.id"), primary_key=True),
    Column("class_id", ForeignKey("classes.id"), primary_key=True),
)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(128))
    role: Mapped[Role] = mapped_column(Enum(Role), default=Role.student)
    name: Mapped[str] = mapped_column(String(64))
    school_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    classes: Mapped[list["Class"]] = relationship(
        secondary=user_class, back_populates="users"
    )


class Class(Base):
    __tablename__ = "classes"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(64))
    grade: Mapped[str] = mapped_column(String(32))
    school_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    users: Mapped[list[User]] = relationship(
        secondary=user_class, back_populates="classes"
    )


class AnswerRecord(Base):
    __tablename__ = "answer_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    question_id: Mapped[str] = mapped_column(String(64), index=True)
    knowledge_tags: Mapped[str] = mapped_column(
        Text, default=""
    )  # JSON array string
    is_correct: Mapped[bool] = mapped_column(Boolean)
    subject: Mapped[str] = mapped_column(String(32), default="math")
    difficulty: Mapped[str] = mapped_column(String(16), default="medium")
    submitted_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
