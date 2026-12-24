# AI Smart Class

A multilingual classroom assistance platform designed for Punjabi, Hindi and English.

## Current Status

This project is under active development.

### Implemented
- FastAPI backend
- SQLite database
- Student, textbook, quiz and question models
- Basic Punjabi (Gurmukhi), Hindi (Devanagari) and English language detection
- Health and database status endpoints

### Planned
- Gemini AI integration (free tier)
- Multilingual AI teaching assistant
- Textbook question answering
- Interactive lessons
- Quiz generation
- Voice assistance
- Student performance analysis
- Web frontend

## Requirements
- Python 3.12 recommended
- pip

## Installation

Clone the repository:

    git clone YOUR_GITHUB_REPOSITORY_URL
    cd AI_SMART_CLASS

Create a virtual environment:

    python -m venv .venv

Activate on Windows PowerShell:

    .\.venv\Scripts\Activate.ps1

Install dependencies:

    cd backend
    python -m pip install -r requirements.txt

## Start the Backend

From the backend directory:

    python -m uvicorn app.main:app --reload

Backend URL: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

## Available API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Project information |
| GET | /health | Health check |
| GET | /database/status | Database status |
| GET | /language/languages | Supported languages |
| POST | /language/analyze | Language analysis |

## Database

SQLite database location: data/classroom.db

The local database is excluded from Git.

## AI Provider

Gemini integration is planned. The intended configuration uses the free tier only. No paid billing is intended.

Never commit API keys or secret credentials.

## License

All Rights Reserved.

Copyright (c) 2026. All rights reserved.
