# EduMentor AI

A multi-agent personalized learning prototype: it profiles a student, plans topics, teaches, tests, tracks progress and recommends what to study next.

## Workflow
Profile → Plan → Adaptive choice → Lesson → Test → Progress

A LangGraph supervisor runs this flow using fixed rules.

## Agents
Supervisor, Profiling, Curriculum, Planner, Tutor, Assessment, Progress, Adaptive, Memory, Research (RAG) and Teacher Support.

## Tech stack
Python, LangGraph, Groq, Pydantic, FastAPI, PostgreSQL, SQLAlchemy, Alembic, ChromaDB, Docker, Pytest

## Run with Docker
```bash
cp .env.example .env   # then add your Groq API key
docker compose up --build -d
Web app: http://127.0.0.1:8001/app
API docs: http://127.0.0.1:8001/docs
```
API docs: http://127.0.0.1:8001/docs

## Other agents
```bash
docker compose exec api python -m agents.research_agent   # PDF questions
docker compose exec api python -m agents.teacher_agent    # worksheets
```
To read a PDF inside Docker, put it in `data/` and enter `data/yourfile.pdf`.

## Tests
```bash
pytest -v
```

## Evaluation
Add your measured results here.

## Limitations
- Single student, no login
- AI-made topics, lessons and answer keys may be wrong
- Official syllabus coverage is not verified
- Scanned PDFs are not supported
- Basic web page for progress, lessons and tests only