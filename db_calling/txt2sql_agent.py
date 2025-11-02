from __future__ import annotations
import os, json
from common.llm import LLMClient
from common.prompts import render_template, _DEFAULT_PROMPTS_DIR
from db_calling.sqlite_setup import setup_db
from db_calling.sqlite_runner import run_select

PROMPTS_DIR = _DEFAULT_PROMPTS_DIR

def generate_sql(question: str) -> str:
    client = LLMClient()
    prompt = render_template(PROMPTS_DIR, "txt2sql.j2", question=question)
    print(prompt)
    msgs = [{"role": "user", "content": prompt}]
    data = client.run_structured(msgs, schema=None, temperature=0.0)
    # data should be {"SQL": "..."}
    sql_query = data.get("SQL")
    if not sql_query:
        raise ValueError("Model did not return SQL")
    return sql_query

def main():
    # 1) ensure db exists
    setup_db()

    # 2) get user input
    question = input("Enter your natural language question: ")

    # 3) generate SQL
    sql_query = generate_sql(question)
    print("======= Generated SQL =======")
    print(sql_query)

    # 4) run SQL
    try:
        rows = run_select(sql_query)
        print("\n======= Results =======")
        if not rows:
            print("(no rows)")
        else:
            # print headers
            headers = rows[0].keys()
            print("\t".join(headers))
            for r in rows:
                print("\t".join(str(r[h]) for h in headers))
    except Exception as e:
        print("Error executing SQL:", e)

if __name__ == "__main__":
    main()
