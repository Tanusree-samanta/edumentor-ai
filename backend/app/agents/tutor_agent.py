import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from tools.calculator import calculate

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
    timeout=30,
)
model = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")

tools = [{
    "type": "function",
    "function": {
        "name": "calculate",
        "description": "Do arithmetic with + - * / and brackets.",
        "parameters": {
            "type": "object",
            "properties": {"expression": {"type": "string"}},
            "required": ["expression"],
        },
    },
}]

messages = [
    {"role": "system", "content": "You are a patient tutor. Use the calculate tool for arithmetic."},
    {"role": "user", "content": input("Ask: ")},
]

for step in range(3):  # limit, so it can't loop forever
    reply = client.chat.completions.create(
        model=model, messages=messages, tools=tools
    ).choices[0].message

    if not reply.tool_calls:
        print("\n" + reply.content)
        break

    messages.append({
        "role": "assistant",
        "tool_calls": [call.model_dump() for call in reply.tool_calls],
    })

    for call in reply.tool_calls:
        expression = json.loads(call.function.arguments)["expression"]
        result = calculate(expression)
        print(f"[tool] {expression} = {result}")
        messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
else:
    print("Stopped: too many steps.")