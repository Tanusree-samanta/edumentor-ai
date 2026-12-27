from pydantic import BaseModel, Field


class Topic(BaseModel):
    name: str
    prerequisites: list[str]
    minutes: int = Field(ge=15, le=300)


class Curriculum(BaseModel):
    topics: list[Topic] = Field(min_length=1, max_length=40)


class Task(BaseModel):
    day: int
    topic: str
    minutes: int


class StudyPlan(BaseModel):
    subject: str
    level: str
    verified: bool = False  # AI-made, not checked against an official syllabus
    tasks: list[Task]