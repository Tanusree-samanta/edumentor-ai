import json
import runpy
from pathlib import Path
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from agents.adaptive_agent import next_step
from agents.assessment_agent import make_test, run_test
from agents.lesson_agent import teach
from agents.progress_agent import main as save_progress
from schemas.plan import StudyPlan


class State(TypedDict, total=False):
    turns: int
    step: dict | None
    taught: bool
    tested: bool
    reported: bool


def read_plan():
    return StudyPlan.model_validate_json(Path("data/plan.json").read_text())


def choose():
    topics = list(dict.fromkeys(
        t.topic for t in read_plan().tasks if not t.topic.startswith("Revise:")
    ))
    path = Path("data/progress.json")
    report = json.loads(path.read_text()) if path.exists() else {}
    return next_step(topics, report)


def supervisor(state: State):
    return {"turns": state.get("turns", 0) + 1}


def route(state: State):
    if state["turns"] > 10:
        return END
    if not Path("data/profile.json").exists():
        return "profile"
    if not Path("data/plan.json").exists():
        return "planner"
    if not state.get("step"):
        return "adaptive"
    if not state["step"]["topic"]:
        print(state["step"]["action"])
        return END
    if not state.get("taught"):
        return "tutor"
    if not state.get("tested"):
        return "assessment"
    if not state.get("reported"):
        return "progress"
    return END


def profile(state: State):
    runpy.run_module("agents.profiling_agent")
    return {"step": None}


def planner(state: State):
    runpy.run_module("agents.planner_agent")
    return {"step": None}


def adaptive(state: State):
    step = choose()
    print(f"\nNext: {step['topic']} ({step['action']})")
    return {"step": step}


def tutor(state: State):
    plan, step = read_plan(), state["step"]
    lesson = teach(plan.level, plan.subject, step["topic"], step["difficulty"])
    print(f"\n{lesson.title}\n\n{lesson.explanation}\n\nExample: {lesson.example}")
    print(f"\nThink about: {lesson.practice_question}")
    input("\nPress Enter to start the test...")
    return {"taught": True}


def assessment(state: State):
    plan, step = read_plan(), state["step"]
    topic = step["topic"]
    test = make_test(plan.level, plan.subject, f"{topic} ({step['difficulty']} difficulty)")
    result = run_test(topic, test)
    path = Path("data/results.json")
    history = json.loads(path.read_text()) if path.exists() else []
    history.append(result.model_dump())
    path.write_text(json.dumps(history, indent=2))
    return {"tested": True}


def progress(state: State):
    print("\n--- Progress ---")
    save_progress()
    step = choose()
    print(f"\nNext time: {step['topic'] or 'revision'} ({step['action']})")
    return {"reported": True}


graph = StateGraph(State)
graph.add_node("supervisor", supervisor)
graph.add_edge(START, "supervisor")
for node in [profile, planner, adaptive, tutor, assessment, progress]:
    graph.add_node(node.__name__, node)
    graph.add_edge(node.__name__, "supervisor")
graph.add_conditional_edges("supervisor", route)

if __name__ == "__main__":
    graph.compile().invoke({})