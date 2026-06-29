from utils.ai import analyze_question, extract_facts
from core.reranker import rerank_results
from core.router_engine import execute_tools

from tools.memory import (
    add_recent,
    remember_fact,
    build_memory_messages,
    save_memory
)


def build_ai_context(question, web_enabled, messages):

    analysis = analyze_question(question)

    tool_result = execute_tools(question, analysis)

    if tool_result.get("calculator_result") is not None:
        return {
            "direct_response": f"Calculation result: {tool_result['calculator_result']}",
            "ai_messages": [],
            "facts": "",
            "analysis": analysis,
            "messages": messages
        }

    web_data = ""
    clean_data = ""
    facts = ""

    if web_enabled:
        web_data = tool_result.get("web_data", "")

        if web_data:
            clean_data = rerank_results(question, web_data)
            facts = extract_facts(question, clean_data)

    prompt = f"""
Current User Message:
{question}

Question Analysis:
{analysis}

Verified Web Facts:
{facts}

Important Rules:

- Understand spelling mistakes automatically.
- Understand user intent.
- Reply ONLY in the user's language.
- Never hallucinate.
- Never invent facts.
- Use Verified Web Facts whenever available.
- If facts are missing, clearly say that you cannot verify the information.
- Be natural.
- Be concise.
- Be accurate.
"""

    messages = remember_fact(messages, question)

    ai_messages = build_memory_messages(messages)

    ai_messages.append({
        "role": "user",
        "content": prompt
    })

    print("\n========== ORCHESTRATOR ==========")
    print("QUESTION :", question)
    print("INTENT   :", analysis.get("intent"))
    print("WEB      :", analysis.get("needs_web"))
    print("SEARCH   :", analysis.get("search_query"))
    print("FACTS    :", facts[:300] if facts else "None")
    print("=================================\n")

    return {
        "direct_response": None,
        "ai_messages": ai_messages,
        "facts": facts,
        "analysis": analysis,
        "messages": messages
    }


def save_conversation(messages, question, answer):

    add_recent(messages, "user", question)
    add_recent(messages, "assistant", answer)

    save_memory(messages)

    return messages