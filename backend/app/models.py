from datetime import datetime, timezone

from sqlalchemy import (
    Column, Integer, String, Text, DateTime,
    ForeignKey
)
from sqlalchemy.orm import relationship

from app.database import Base


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    student_code = Column(String(50), unique=True, nullable=False, index=True)
    grade = Column(String(20), nullable=False)
    preferred_language = Column(String(20), default="Punjabi")
    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )


class Textbook(Base):
    __tablename__ = "textbooks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    subject = Column(String(100), nullable=False)
    grade = Column(String(20), nullable=False)
    language = Column(String(30), nullable=False)
    file_path = Column(Text, nullable=True)
    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )


class Quiz(Base):
    __tablename__ = "quizzes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    subject = Column(String(100), nullable=False)
    grade = Column(String(20), nullable=False)
    language = Column(String(30), default="Punjabi")
    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    questions = relationship(
        "Question",
        back_populates="quiz",
        cascade="all, delete-orphan"
    )


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    quiz_id = Column(
        Integer,
        ForeignKey("quizzes.id", ondelete="CASCADE"),
        nullable=False
    )
    question_text = Column(Text, nullable=False)
    option_a = Column(Text, nullable=False)
    option_b = Column(Text, nullable=False)
    option_c = Column(Text, nullable=False)
    option_d = Column(Text, nullable=False)
    correct_option = Column(String(1), nullable=False)
    explanation = Column(Text, nullable=True)
    marks = Column(Integer, default=1)

    quiz = relationship("Quiz", back_populates="questions")
