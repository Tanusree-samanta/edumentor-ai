from database.db import load_history


def past_mistakes(topic: str, limit: int = 3) -> list[str]:
    mistakes = [m for r in load_history() if r["topic"] == topic for m in r["mistakes"]]
    return list(dict.fromkeys(reversed(mistakes)))[:limit]  # newest first, no repeats