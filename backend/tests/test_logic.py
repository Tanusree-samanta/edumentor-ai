from agents.adaptive_agent import next_step
from agents.progress_agent import analyse
from tools.calculator import calculate


def attempt(score):
    return {"topic": "Fractions", "score": score, "total": 5}


def test_calculator():
    assert calculate("2 + 3 * 4") == "14"


def test_calculator_blocks_code():
    assert calculate("__import__('os')").startswith("Error")


def test_strong_and_weak():
    assert analyse([attempt(4)])["Fractions"]["status"] == "strong"
    assert analyse([attempt(2)])["Fractions"]["status"] == "weak"


def test_only_last_three_attempts_count():
    history = [attempt(0), attempt(5), attempt(5), attempt(5)]
    assert analyse(history)["Fractions"]["percent"] == 100


def test_weak_topic_is_not_skipped():
    step = next_step(["A", "B"], {"A": {"status": "weak"}})
    assert step["topic"] == "A"
    assert step["difficulty"] == "easy"


def test_moves_on_after_strong():
    step = next_step(["A", "B"], {"A": {"status": "strong"}})
    assert step["topic"] == "B"