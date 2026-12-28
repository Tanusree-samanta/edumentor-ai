from pydantic import BaseModel, Field

from schemas.profile import Question


class MCQ(Question):
    explanation: str


class Test(BaseModel):
    questions: list[MCQ] = Field(min_length=5, max_length=5)


class Result(BaseModel):
    topic: str
    score: int
    total: int
    mistakes: list[str]