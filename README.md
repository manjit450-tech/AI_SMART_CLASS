# AI Smart Class

**A multilingual AI-powered classroom assistance platform for Punjabi, Hindi and English.**

AI Smart Class is an educational technology project under active development. Its goal is to help students and teachers through multilingual explanations, interactive learning and AI-powered educational tools.

## Project Status

**Development stage:** Early development

### Implemented
- FastAPI backend
- SQLite database
- SQLAlchemy models for students, textbooks, quizzes and questions
- Basic Punjabi (Gurmukhi), Hindi (Devanagari) and English language detection
- Health and database status endpoints
- Language analysis endpoint
- Separate Gemini multilingual evaluation tools
- Offline Punjabi Gurmukhi script validation and correction workflow

### Under Development / Planned
- Ollama local AI provider integration
- Optional Gemini cloud AI provider integration
- Multilingual AI teaching assistant
- Textbook question answering
- Interactive lessons and quiz generation
- Voice-based learning assistance
- Student performance analysis
- Web frontend

**Important:** AI providers are not yet integrated into the working FastAPI backend. Evaluation scripts are separate tools.

## Technology Stack

- Python 3.12
- FastAPI
- SQLite
- SQLAlchemy
- Ollama (local AI testing)
- Google Gemini API (separate evaluation testing)

## Requirements

- Windows 10/11, Linux or macOS
- Python 3.12 recommended
- pip
- Git

## Installation

### 1. Clone the repository

    git clone https://github.com/manjit450-tech/AI_SMART_CLASS.git
    cd AI_SMART_CLASS

### 2. Create a virtual environment

    python -m venv backend/.venv

### 3. Activate the virtual environment

Windows PowerShell:

    .\backend\.venv\Scripts\Activate.ps1

Windows Command Prompt:

    backend\.venv\Scripts\activate.bat

Linux / macOS:

    source backend/.venv/bin/activate

### 4. Install backend dependencies

Run from the project root:

    python -m pip install --upgrade pip
    python -m pip install -r backend/requirements.txt

## Start the Backend

From the project root:

    cd backend
    python -m uvicorn app.main:app --reload

Backend URL: http://127.0.0.1:8000

Interactive API documentation: http://127.0.0.1:8000/docs

Alternative API documentation: http://127.0.0.1:8000/redoc

Press Ctrl+C to stop the server.

## Available API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Project information |
| GET | /health | Health check |
| GET | /database/status | Database connectivity |
| GET | /language/languages | Supported languages |
| POST | /language/analyze | Basic language analysis |

Language analysis currently performs basic script-based detection. AI translation and AI-generated teaching responses are not yet implemented.

## Database

The application uses SQLite.

Database location:

    data/classroom.db

The database is created locally when the backend initializes. Local database files are excluded from Git.

## AI Providers

### Ollama — Local AI

Ollama is being evaluated as a local AI provider. It allows experimentation with locally running language models without sending prompts to a cloud AI service.

Backend integration is planned, not yet implemented.

Official website: https://ollama.com/

### Google Gemini — Optional Cloud AI

Google Gemini has been tested separately for multilingual educational response generation.

Evaluation tools are available in the evaluation directory.

Install the optional evaluation dependency from the project root:

    python -m pip install -r evaluation/requirements.txt

Create a local file named backend/.env containing:

    GEMINI_API_KEY=your_api_key_here

Replace the placeholder with your own API key. Never publish this file or share your key.

Run evaluation scripts from the project root, for example:

    python evaluation/run_gemini_evaluation.py

Evaluation scripts may make API requests. Check model availability, quota and pricing conditions in Google AI Studio before running them. Free-tier availability and limits can change. Do not enable paid billing unless you explicitly intend to.

## Multilingual Evaluation

The evaluation directory contains tools for:

- Testing Gemini-generated educational responses
- Checking multilingual response quality
- Checking Punjabi Gurmukhi script consistency
- Identifying foreign-script characters
- Testing reviewed text corrections
- Preserving original responses when corrections fail

Automatic script validation does not guarantee grammatical correctness, scientific accuracy or educational quality.

See the verification documents in evaluation for recorded test results.

## Security

- Never commit .env files.
- Never publish API keys or credentials.
- Local SQLite databases are excluded from Git.
- Evaluation outputs and generated reports are excluded from Git.
- Use your own API credentials when running cloud evaluations.

## Contributing

AI Smart Class is under active development.

Suggestions, bug reports and improvements are welcome through GitHub Issues.

Repository: https://github.com/manjit450-tech/AI_SMART_CLASS

## License

**All Rights Reserved.**

Copyright (c) 2026. All rights reserved.

No permission is granted to copy, redistribute, modify, or commercially use this project without prior written permission from the copyright holder.
