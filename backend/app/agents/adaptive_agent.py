import json
from pathlib import Path

from backend.app.database.db import load_plan
from schemas.plan import StudyPlan

ACTIONS = {
    "new": ("Learn this topic, then take the test", "medium"),
    "weak": ("Relearn it with a simpler explanation and examples", "easy"),
    "developing": ("Practise more, then retake the test", "medium"),
}


def next_step(topics: list[str], report: dict) -> dict:
    for topic in topics:
        status = report.get(topic, {}).get("status", "new")
        if status != "strong":
            action, difficulty = ACTIONS[status]
            return {"topic": topic, "status": status,
                    "action": action, "difficulty": difficulty}
    return {"topic": None, "status": "complete",
            "action": "All topics are strong. Take a mixed revision test.",
            "difficulty": "hard"}


def main():
    plan = StudyPlan.model_validate(load_plan())
    path = Path("data/progress.json")
    report = json.loads(path.read_text()) if path.exists() else {}

    topics = list(dict.fromkeys(
        t.topic for t in plan.tasks if not t.topic.startswith("Revise:")
    ))
    step = next_step(topics, report)
    Path("data/next_step.json").write_text(json.dumps(step, indent=2))

    print(f"Topic: {step['topic'] or 'All done'}")
    print(f"Do this: {step['action']}")
    print(f"Difficulty: {step['difficulty']}")


if __name__ == "__main__":
    main()