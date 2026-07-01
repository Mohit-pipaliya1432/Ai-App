from utils.ai import analyze_question, extract_facts
from core.reranker import rerank_results

from brain.reasoning import reason_about_question
from planner.planner import create_plan

from tools.memory import (
    add_recent,
    remember_fact,
    build_memory_messages,
    get_recent_context,
    save_memory
)

from tools.calculator import calculate
from tools.web import search_web
from agents.formatter_agent import format_direct_answer
from prompts.system_prompt import SYSTEM_PROMPT


def direct_response(messages, question, answer, analysis=None, facts=""):
    add_recent(messages, "user", question)
    add_recent(messages, "assistant", answer)
    save_memory(messages)

    return {
        "direct_response": answer,
        "ai_messages": [],
        "facts": facts,
        "analysis": analysis or {},
        "messages": messages
    }


def build_ai_context(question, web_enabled, messages):

    # First save useful user details like name/language preference
    messages = remember_fact(messages, question)

    # Understand current question
    reason = reason_about_question(question, messages)
    plan = create_plan(question, reason)

    # Follow-up context must always exist
    recent_context = ""

    if reason.get("category") == "followup":
        recent_context = get_recent_context(messages)

        if not recent_context:
            return direct_response(
                messages,
                question,
                "Shu apu? Thodu clearly kaho ke tamne shu joiye chhe."
            )

    # Direct answers: identity, name, time, date, preference, etc.
    if plan.get("use_direct_answer"):
        return direct_response(
            messages,
            question,
            reason.get("direct_answer", "")
        )

    # Calculator
    if plan.get("use_calculator"):
        result = calculate(question)

        formatted = format_direct_answer(
            question,
            "calculator",
            result
        )

        return direct_response(
            messages,
            question,
            formatted
        )

    # AI analysis only for non-direct answers
    analysis = analyze_question(question)

    facts = ""

    # Web search only when planner says web needed
    if plan.get("use_web") and web_enabled:
        search_query = analysis.get("search_query") or question
        web_data = search_web(search_query)

        if web_data:
            clean_data = rerank_results(question, web_data)
            facts = extract_facts(question, clean_data)

    if facts:
        facts_section = f"Verified Web Facts:\n{facts}"
    else:
        facts_section = "Verified Web Facts: Not used for this question."

    # Use recent context for memory/follow-up cases
    if plan.get("use_memory") or reason.get("category") == "followup":
        recent_context = get_recent_context(messages)

    prompt = f"""
{SYSTEM_PROMPT}

Current User Message:
{question}

Recent Conversation Context:
{recent_context}

Reasoning:
{reason}

Plan:
{plan}

{facts_section}

Final Instruction:
- Give the best possible answer to the user's current message.
- Do not repeat the question.
- Do not answer with the same text user typed.
- If user asks what you can do, explain NEXORA AI capabilities.
- If user asks for English replies, confirm in English.
- If user asks a follow-up like "ha apo", use Recent Conversation Context.
"""

    ai_messages = build_memory_messages(messages)

    ai_messages.insert(0, {
        "role": "system",
        "content": SYSTEM_PROMPT
    })

    ai_messages.append({
        "role": "user",
        "content": prompt
    })

    print("\n========== ORCHESTRATOR ==========")
    print("QUESTION :", question)
    print("REASON   :", reason)
    print("PLAN     :", plan)
    print("INTENT   :", analysis.get("intent"))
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