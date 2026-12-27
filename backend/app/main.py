import os

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError
from pydantic import ValidationError

from schemas.lesson import Lesson

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
model = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")

if not api_key:
    raise SystemExit("GROQ_API_KEY is missing. Check your .env file.")

client = OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1", timeout=30)

level = input("Class or level: ").strip()
subject = input("Subject: ").strip()
topic = input("Topic: ").strip()
if not (level and subject and topic):
    raise SystemExit("Please fill in all three.")

system_prompt = (
    "You are a patient tutor. Use simple words. "
    "Reply only in JSON with these string fields: "
    "title, explanation, example, practice_question."
)

try:
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Level: {level}\nSubject: {subject}\nTopic: {topic}"},
        ],
        response_format={"type": "json_object"},
    )
    lesson = Lesson.model_validate_json(response.choices[0].message.content)
except OpenAIError as error:
    raise SystemExit(f"The request failed: {error}")
except ValidationError:
    raise SystemExit("The AI reply had the wrong format. Please run it again.")

print(f"\n{lesson.title}\n\n{lesson.explanation}")
print(f"\nExample: {lesson.example}")
print(f"\nTry this: {lesson.practice_question}")