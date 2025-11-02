# pip install openai dotenv
from openai import OpenAI
from dotenv import load_dotenv
import os


load_dotenv()
openai_api_key = os.getenv("OPENAI_API_KEY")

SYSTEM_PROMPT = """You are an expert coding assistant. 
                    Use the retrieved code context and user history to help with code understanding, 
                    editing, or answering questions. If you edit code, return only the code, 
                    else give a clear, concise answer."""

def build_prompt(user_query):
    prompt = (
        f"{SYSTEM_PROMPT}\n\n"

        f"User's current question:\n{user_query}"
    )
    return prompt

def ask_agent(user_query, model="gpt-4o-mini"):

    prompt = build_prompt(user_query)
    client = OpenAI(api_key=openai_api_key)
    response = client.chat.completions.create(model=model,
                                              messages=[{"role": "system", "content": SYSTEM_PROMPT},{"role": "user", "content": prompt}],
                                              temperature=0)
    answer = response.choices[0].message.content
    return answer

def extract_code_from_answer(answer):
    """
    Tries to extract code block from LLM answer.
    Returns (code, rest_of_answer)
    """
    import re
    code_blocks = re.findall(r"```(?:python)?\n(.*?)\n```", answer, re.DOTALL)
    if code_blocks:
        code = code_blocks[0]
        non_code = answer.replace(f"```python\n{code}\n```", "")
        return code, non_code
    return None, answer
