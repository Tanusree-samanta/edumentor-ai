import json
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from agents.assessment_agent import make_test
from agents.lesson_agent import teach
from agents.progress_agent import analyse
from graph.supervisor import choose, read_plan
from schemas.assessment import Result
from agents.progress_agent import main as save_progress
from database.db import load_history, load_plan, save_result
from fastapi.responses import RedirectResponse

app = FastAPI(title="EduMentor AI")
pending = {}  # tests waiting for answers (cleared on restart)



class Answers(BaseModel):
    answers: list[int]  # 0-3, one per question


def current_step():
    if not load_plan():
        raise HTTPException(404, "Create a study plan first.")
    step = choose()
    if not step["topic"]:
        raise HTTPException(409, "All topics are complete.")
    return step





@app.get("/next")
def get_next():
    return current_step()


@app.get("/progress")
def get_progress():
    return analyse(load_history())


@app.post("/lesson")
def lesson():
    step, plan = current_step(), read_plan()
    return teach(plan.level, plan.subject, step["topic"], step["difficulty"])


@app.post("/test")
def new_test():
    step, plan = current_step(), read_plan()
    test = make_test(plan.level, plan.subject, step["topic"])
    test_id = str(uuid.uuid4())
    pending[test_id] = (step["topic"], test)
    return {
        "test_id": test_id,
        "questions": [{"question": q.question, "options": q.options} for q in test.questions],
    }


@app.post("/test/{test_id}/submit")
def submit(test_id: str, body: Answers):
    if test_id not in pending:
        raise HTTPException(404, "Test not found.")
    topic, test = pending[test_id]
    if len(body.answers) != len(test.questions):
        raise HTTPException(422, "Answer every question.")
    pending.pop(test_id)

    wrong = [q for q, a in zip(test.questions, body.answers) if q.answer != a]
    result = Result(
        topic=topic,
        score=len(test.questions) - len(wrong),
        total=len(test.questions),
        mistakes=[q.question for q in wrong],
    )
    save_result(result.model_dump())
    save_progress()
    return {
        "score": result.score,
        "total": result.total,
        "review": [{"question": q.question, "correct": q.answer, "explanation": q.explanation}
                   for q in wrong],
    }

from fastapi.responses import FileResponse


@app.get("/app", include_in_schema=False)
def web():
    return FileResponse("frontend/index.html")

import base64
import os
import secrets

from fastapi import Request
from fastapi.responses import Response


@app.middleware("http")
async def require_password(request: Request, call_next):
    password = os.getenv("APP_PASSWORD")
    if password:
        expected = "Basic " + base64.b64encode(f"tanu:{password}".encode()).decode()
        given = request.headers.get("authorization", "")
        if not secrets.compare_digest(given.encode(), expected.encode()):
            return Response(status_code=401, headers={"WWW-Authenticate": "Basic"})
    return await call_next(request)




@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse("/app")
