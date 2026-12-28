import os

from dotenv import load_dotenv
from openai import OpenAI

from schemas.lesson import Lesson
from agents.memory_agent import past_mistakes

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
    mistakes = past_mistakes(topic)
    if mistakes:
        prompt += (
        " Keep the explanation short and include only facts you are sure of. "
        "practice_question must be one open question, with no options or answer."
    )
        print(f"[memory] using {len(mistakes)} past mistakes")

    reply = client.chat.completions.create(
        model=os.getenv("LLM_MODEL", "openai/gpt-oss-20b"),
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )
    return Lesson.model_validate_json(reply.choices[0].message.content)