from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text

from app.database import init_db, engine
from app.language_engine.service import (
    analyze_text,
    SUPPORTED_LANGUAGES
)

app = FastAPI(
    title="AI Multilingual Classroom Assistance",
    description="An AI-powered multilingual teaching and learning platform.",
    version="1.0.0"
)


@app.on_event("startup")
def startup():
    init_db()


class LanguageRequest(BaseModel):
    text: str = Field(min_length=1, max_length=10000)
    target_language: str


@app.get("/")
def home():
    return {
        "project": "AI Multilingual Classroom Assistance",
        "status": "running",
        "version": "1.0.0",
        "languages": ["Punjabi", "Hindi", "English"],
        "modules": [
            "Multilingual AI Assistant",
            "Textbook Question Answering",
            "Voice Assistance",
            "Interactive Lessons",
            "Quiz Generation",
            "Student Performance Analysis"
        ]
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "AI Classroom Backend",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


@app.get("/database/status")
def database_status():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "database": "connected",
            "type": "SQLite",
            "status": "healthy"
        }

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Database connection failed: {error}"
        )


@app.get("/language/languages")
def available_languages():
    return {
        "supported_languages": SUPPORTED_LANGUAGES,
        "count": len(SUPPORTED_LANGUAGES)
    }


@app.post("/language/analyze")
def language_analysis(request: LanguageRequest):
    try:
        return analyze_text(
            request.text,
            request.target_language
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
