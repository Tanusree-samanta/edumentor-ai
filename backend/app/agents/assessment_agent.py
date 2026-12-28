import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from schemas.assessment import Result, Test
from schemas.plan import StudyPlan

load_dotenv()


def make_test(level: str, subject: str, topic: str) -> Test:
    client = OpenAI(
        api_key=os.getenv("GROQ_API_KEY"),
        base_url="https://api.groq.com/openai/v1",
        timeout=30,
    )
    prompt = (
        f"Write 5 multiple-choice questions for level {level}, subject {subject}, "
        f"topic {topic}. Reply only in JSON: "
        '{"questions": [{"question": "...", "options": ["a","b","c","d"], '
        '"answer": 0, "explanation": "..."}]} where answer is the correct index 0-3.'
    )
    reply = client.chat.completions.create(
        model=os.getenv("LLM_MODEL", "openai/gpt-oss-20b"),
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )
    return Test.model_validate_json(reply.choices[0].message.content)


def run_test(topic: str, test: Test) -> Result:
    score, mistakes = 0, []
    for q in test.questions:
        print(f"\n{q.question}")
        for number, option in enumerate(q.options, start=1):
            print(f"  {number}. {option}")
        choice = input("Your answer (1-4): ").strip()
        while choice not in ("1", "2", "3", "4"):
            choice = input("Type 1, 2, 3 or 4: ").strip()
        if int(choice) - 1 == q.answer:
            score += 1
            print("Correct!")
        else:
            mistakes.append(q.question)
            print(f"Answer: {q.options[q.answer]}\n{q.explanation}")
    return Result(topic=topic, score=score, total=len(test.questions), mistakes=mistakes)


def main():
    plan = StudyPlan.model_validate_json(Path("data/plan.json").read_text())
    topics = list(dict.fromkeys(
        t.topic for t in plan.tasks if not t.topic.startswith("Revise:")
    ))
    for number, topic in enumerate(topics, start=1):
        print(f"{number}. {topic}")
    pick = input("Choose a topic number: ").strip()
    if not (pick.isdecimal() and 0 < int(pick) <= len(topics)):
        raise SystemExit("Invalid topic number.")
    topic = topics[int(pick) - 1]

    result = run_test(topic, make_test(plan.level, plan.subject, topic))

    path = Path("data/results.json")
    history = json.loads(path.read_text()) if path.exists() else []
    history.append(result.model_dump())
    path.write_text(json.dumps(history, indent=2))
    print(f"\nScore: {result.score}/{result.total}. Saved.")


if __name__ == "__main__":
    main()