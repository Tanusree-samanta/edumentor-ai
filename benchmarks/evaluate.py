import os
import time

from dotenv import load_dotenv
from openai import OpenAI

from rag.store import search

load_dotenv()

ANSWER_CASES = [
    ("What is 15% of 200? Number only.", "30"),
    ("What is 3/4 + 1/8? Fraction only.", "7/8"),
    ("Chemical symbol of sodium? Symbol only.", "Na"),
    ("Capital of West Bengal? Name only.", "Kolkata"),
    ("SI unit of force? Name only.", "newton"),
    ("Year India became independent? Year only.", "1947"),
]
# Add from your own PDF: ("your question", page_number_with_the_answer)
RETRIEVAL_CASES = []


def clean(text):
    return text.strip().strip(".*").lower()


client = OpenAI(api_key=os.getenv("GROQ_API_KEY"),
                base_url="https://api.groq.com/openai/v1", timeout=30)
correct, tokens, seconds = 0, 0, 0.0

for question, expected in ANSWER_CASES:
    start = time.perf_counter()
    reply = client.chat.completions.create(
        model=os.getenv("LLM_MODEL", "openai/gpt-oss-20b"),
        messages=[{"role": "user", "content": question}],
    )
    seconds += time.perf_counter() - start
    tokens += reply.usage.total_tokens
    answer = reply.choices[0].message.content
    ok = clean(answer) == clean(expected)
    correct += ok
    print("PASS" if ok else "FAIL", question, "->", answer)

total = len(ANSWER_CASES)
print(f"\nCorrect: {correct}/{total}")
print(f"Average time: {seconds / total:.2f}s, average tokens: {tokens / total:.0f}")

if RETRIEVAL_CASES:
    hits = sum(page in [m["page"] for _, m in search(q)] for q, page in RETRIEVAL_CASES)
    print(f"Right page found: {hits}/{len(RETRIEVAL_CASES)}")