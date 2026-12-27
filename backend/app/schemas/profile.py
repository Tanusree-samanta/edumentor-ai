from pydantic import BaseModel, Field


class Question(BaseModel):
    question: str
    options: list[str] = Field(min_length=4, max_length=4)
    answer: int = Field(ge=0, le=3)


class Quiz(BaseModel):
    questions: list[Question] = Field(min_length=3, max_length=3)


class StudentProfile(BaseModel):
    name: str
    level: str
    subject: str
    goal: str
    daily_minutes: int = Field(gt=0, le=600)
    score: int
    knowledge_level: str