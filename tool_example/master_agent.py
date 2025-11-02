from __future__ import annotations
import os, json
from common.llm import LLMClient
from common.prompts import render_template
from tool_example.tools.weather import get_weather
from tool_example.tools.exchange import get_fx
from tool_example.tools.flights import get_flight_status

PROMPTS_DIR = os.path.join(os.path.dirname(__file__),"prompts")
print(PROMPTS_DIR)
def route_intent(user_text: str) -> dict:
    client = LLMClient()
    prompt = render_template(PROMPTS_DIR, "tool_router.j2", user_text=user_text)
    msgs = [{"role": "user", "content": prompt}]
    route = client.run_structured(msgs, schema=None, temperature=0.0)
    return route

def finalize_answer(user_text: str, tool_result: dict) -> str:
    client = LLMClient()
    prompt = render_template(
        PROMPTS_DIR,
        "final_response.j2",
        user_text=user_text,
        tool_result=json.dumps(tool_result, ensure_ascii=False),
    )
    msgs = [{"role": "user", "content": prompt}]
    return client.chat_text(msgs, temperature=0.2)

def execute_tool(tool_name: str, args: dict) -> dict:
    if tool_name == "weather.lookup":
        return get_weather(args.get("city", ""), args.get("country"))
    if tool_name == "fx.convert":
        return get_fx(args.get("base", "USD"), args.get("target", "INR"))
    if tool_name == "flight.status":
        return get_flight_status(args.get("flight_number", ""))
    if tool_name == "none":
        return {"info": "no tool needed"}
    return {"error": f"unknown tool {tool_name}"}

def master_agent(user_text: str) -> str:
    route = route_intent(user_text)
    tool_name = route.get("tool_name", "none")
    args = route.get("args", {})
    tool_result = execute_tool(tool_name, args)
    final_answer = finalize_answer(user_text, tool_result)
    return final_answer

if __name__ == "__main__":
    print("Ask: weather, currency, or flight. Type 'exit' to quit.")
    while True:
        q = input("\nYou: ")
        if q.lower() in ("exit", "quit"):
            break
        ans = master_agent(q)
        print("Agent:", ans)
