from pydantic import BaseModel


class Lesson(BaseModel):
    title: str
    explanation: str
    example: str
    practice_question: str