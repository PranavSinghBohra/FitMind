from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from config import OPENAI_API_KEY
from services.plan_generator import plan_store
import json

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7, api_key=OPENAI_API_KEY)

chat_history_store = {}

prompt = PromptTemplate(
    input_variables=["plan", "history", "message"],
    template="""
You are a fitness coach assistant. The user has been given the following fitness plan:

{plan}

Conversation so far:
{history}

User says: {message}

If the user wants to adjust the plan (e.g. remove dairy, swap an exercise), return the full updated plan as JSON inside <plan> tags, followed by a plain text explanation.

If the user is just asking a question, answer it in plain text only. Do not go outside the scope of the plan.
"""
)

async def chat(session_id: str, message: str):
    plan = plan_store.get(session_id)
    if not plan:
        return {"response": "No plan found. Please generate a plan first."}

    history = chat_history_store.get(session_id, [])
    history_text = "\n".join([f"{m['role']}: {m['content']}" for m in history])

    chain = prompt | llm
    response = chain.invoke({
        "plan": json.dumps(plan),
        "history": history_text,
        "message": message
    })

    reply = response.content

    if "<plan>" in reply and "</plan>" in reply:
        import re
        plan_json = re.search(r"<plan>(.*?)</plan>", reply, re.DOTALL)
        if plan_json:
            updated_plan = json.loads(plan_json.group(1).strip())
            plan_store[session_id] = updated_plan

        text_response = re.sub(r"<plan>.*?</plan>", "", reply, flags=re.DOTALL).strip()
    else:
        text_response = reply

    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": text_response})
    chat_history_store[session_id] = history

    return {"response": text_response, "plan": plan_store[session_id]}