import os

from dotenv import load_dotenv
from openai import OpenAI

from schemas.plan import Curriculum
from schemas.profile import StudentProfile

load_dotenv()


def build_curriculum(profile: StudentProfile, request: str) -> Curriculum:
    client = OpenAI(
        api_key=os.getenv("GROQ_API_KEY"),
        base_url="https://api.groq.com/openai/v1",
        timeout=30,
    )
    prompt = (
        f"Student level: {profile.level}. Subject: {profile.subject}. "
        "A number from 1 to 12 means school class. Never go above that level. "
        'Reply only in JSON: {"topics": [{"name": "...", "prerequisites": [], "minutes": 60}]}. '
        "minutes must be 15 to 300. prerequisites may only name earlier topics.\n"
        f"{request}"
    )
    reply = client.chat.completions.create(
        model=os.getenv("LLM_MODEL", "openai/gpt-oss-20b"),
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )
    curriculum = Curriculum.model_validate_json(reply.choices[0].message.content)

    seen = set()
    for topic in curriculum.topics:
        if not set(topic.prerequisites) <= seen:
            raise ValueError(f"Wrong topic order at: {topic.name}. Run again.")
        seen.add(topic.name)
    return curriculum