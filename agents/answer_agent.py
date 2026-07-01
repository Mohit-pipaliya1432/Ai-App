from models.groq import stream_ai


def build_prompt(question, analysis, reason, plan, facts_section):
    return f"""
Current User Message:
{question}

Question Analysis:
{analysis}

Reasoning:
{reason}

Execution Plan:
{plan}

{facts_section}

Rules:

- Answer only the current user message.
- Never mix previous unrelated topics.
- Reply in the user's language.
- If verified facts exist, use them.
- If verified facts are missing for live information, clearly say so.
- Give clean, professional answers.
"""


def stream_answer(question, analysis, reason, plan, facts_section, ai_messages):

    prompt = build_prompt(
        question,
        analysis,
        reason,
        plan,
        facts_section
    )

    ai_messages.append({
        "role": "user",
        "content": prompt
    })

    return stream_ai(ai_messages)