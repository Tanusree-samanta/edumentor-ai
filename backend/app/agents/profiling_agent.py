import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from schemas.profile import Quiz, StudentProfile

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
    timeout=30,
)
model = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")

name = input("Nickname: ").strip()
level = input("Class or level: ").strip()
subject = input("Subject: ").strip()
goal = input("Goal: ").strip()
minutes = input("Study minutes per day: ").strip()
while not (minutes.isdecimal() and 0 < int(minutes) <= 600):
    minutes = input("Enter a number from 1 to 600: ").strip()

prompt = (
    f"Write 3 multiple-choice questions for level {level}, subject {subject}, "
    "from easy to hard. Reply only in JSON: "
    '{"questions": [{"question": "...", "options": ["a","b","c","d"], "answer": 0}]} '
    "where answer is the index (0-3) of the correct option."
)
reply = client.chat.completions.create(
    model=model,
    messages=[{"role": "user", "content": prompt}],
    response_format={"type": "json_object"},
)
quiz = Quiz.model_validate_json(reply.choices[0].message.content)

score = 0
for q in quiz.questions:
    print(f"\n{q.question}")
    for number, option in enumerate(q.options, start=1):
        print(f"  {number}. {option}")
    if input("Your answer (1-4): ").strip() == str(q.answer + 1):
        score += 1

knowledge = ["beginner", "beginner", "intermediate", "advanced"][score]

profile = StudentProfile(
    name=name, level=level, subject=subject, goal=goal,
    daily_minutes=int(minutes), score=score, knowledge_level=knowledge,
)
Path("data").mkdir(exist_ok=True)
Path("data/profile.json").write_text(profile.model_dump_json(indent=2))
print(f"\nScore: {score}/3. Starting level: {knowledge}. Profile saved.")