import os

from dotenv import load_dotenv
from openai import OpenAI

from schemas.lesson import Lesson

load_dotenv()


def teach(level: str, subject: str, topic: str, difficulty: str) -> Lesson:
    client = OpenAI(
        api_key=os.getenv("GROQ_API_KEY"),
        base_url="https://api.groq.com/openai/v1",
        timeout=30,
    )
    prompt = (
        f"Teach {topic} ({subject}) to level {level} at {difficulty} difficulty. "
        "Reply only in JSON with string fields: "
        "title, explanation, example, practice_question."
    )
    reply = client.chat.completions.create(
        model=os.getenv("LLM_MODEL", "openai/gpt-oss-20b"),
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )
    return Lesson.model_validate_json(reply.choices[0].message.content)