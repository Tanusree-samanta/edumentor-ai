import json
from pathlib import Path
from database.db import load_history

def analyse(history: list[dict]) -> dict:
    attempts = {}
    for result in history:
        attempts.setdefault(result["topic"], []).append(result)

    report = {}
    for topic, results in attempts.items():
        recent = results[-3:]
        correct = sum(r["score"] for r in recent)
        total = sum(r["total"] for r in recent)
        percent = round(100 * correct / total)
        if percent >= 80:
            status = "strong"
        elif percent >= 50:
            status = "developing"
        else:
            status = "weak"
        report[topic] = {"percent": percent, "status": status, "attempts": len(results)}
    return report


def main():
    history = load_history()
    path = Path("data/results.json")
    if not path.exists():
        raise SystemExit("No results yet. Run the assessment agent first.")
    report = analyse(history)

    report = analyse(json.loads(path.read_text()))
    Path("data/progress.json").write_text(json.dumps(report, indent=2))

    for topic, info in sorted(report.items(), key=lambda item: item[1]["percent"]):
        print(f"{topic}: {info['percent']}% ({info['status']}, {info['attempts']} attempts)")


if __name__ == "__main__":
    main()