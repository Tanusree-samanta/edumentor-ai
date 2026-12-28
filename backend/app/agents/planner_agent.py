from pathlib import Path
from backend.app.database.db import load_profile
from tools.syllabus_input import get_request

from agents.curriculum_agent import build_curriculum
from schemas.plan import StudyPlan, Task
from schemas.profile import StudentProfile

profile = StudentProfile.model_validate(load_profile())
level = input("Class: ").strip()
subject = input("Subject: ").strip()
if not (level and subject):
    raise SystemExit("Please enter class and subject.")
profile = profile.model_copy(update={"level": level, "subject": subject})
curriculum = build_curriculum(profile, get_request())

tasks = []
day, left = 1, profile.daily_minutes
for topic in curriculum.topics:
    for label, needed in [(topic.name, topic.minutes), (f"Revise: {topic.name}", 15)]:
        while needed > 0:
            if left == 0:
                day, left = day + 1, profile.daily_minutes
            used = min(needed, left)
            tasks.append(Task(day=day, topic=label, minutes=used))
            needed -= used
            left -= used

plan = StudyPlan(subject=profile.subject, level=profile.level, tasks=tasks)
Path("data/plan.json").write_text(plan.model_dump_json(indent=2))

for task in plan.tasks:
    print(f"Day {task.day}: {task.topic} ({task.minutes} min)")
print("\nSaved. Note: check these topics against your official syllabus.")