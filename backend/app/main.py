import os

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
model = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")

if not api_key:
    raise SystemExit("GROQ_API_KEY is missing. Check your .env file.")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1",
    timeout=30,
)

question = input("Ask EduMentor: ").strip()
if not question:
    raise SystemExit("Please type a question.")

try:
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a patient tutor. Use simple words and one example."},
            {"role": "user", "content": question},
        ],
    )
    print("\n" + response.choices[0].message.content)
except OpenAIError as error:
    print(f"The request failed: {error}")