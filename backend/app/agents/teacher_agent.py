import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from agents.progress_agent import analyse
from database.db import load_history, load_plan

load_dotenv()


def main():
    plan, history = load_plan(), load_history()
    if not (plan and history):
        raise SystemExit("A study plan and at least one test are needed.")

    report = analyse(history)
    topics = {t["topic"] for t in plan["tasks"]}
    report = {name: info for name, info in report.items() if name in topics}
    if not report:
        raise SystemExit("Take a test on the current plan first.")

    weakest = min(report, key=lambda name: report[name]["percent"])
    for name, info in report.items():
        print(f"{name}: {info['percent']}% ({info['status']})")

    client = OpenAI(api_key=os.getenv("GROQ_API_KEY"),
                    base_url="https://api.groq.com/openai/v1", timeout=30)
    reply = client.chat.completions.create(
        model=os.getenv("LLM_MODEL", "openai/gpt-oss-20b"),
        messages=[{"role": "user", "content":
                   f"Draft a short lesson plan and a 5-question worksheet with an "
                   f"answer key for class {plan['level']} {plan['subject']}, "
                   f"topic: {weakest}. Use Markdown."}],
    )
    draft = reply.choices[0].message.content
    print("\n" + draft)

    if input("\nApprove and save? (y/n): ").strip().lower() != "y":
        raise SystemExit("Draft discarded.")
    Path("data/teacher").mkdir(parents=True, exist_ok=True)
    Path("data/teacher/worksheet.md").write_text(draft)
    print("Saved to data/teacher/worksheet.md. You can edit it there.")


if __name__ == "__main__":
    main()