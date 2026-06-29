from utils.ai import ask_ai
from prompts.verifier_prompt import VERIFY_PROMPT


def verify_answer(question, facts, answer):
    prompt = f"""
{VERIFY_PROMPT}

User Question:
{question}

Verified Facts:
{facts}

Draft Answer:
{answer}
"""

    try:
        result = ask_ai([
            {
                "role": "user",
                "content": prompt
            }
        ])

        return result.strip()

    except Exception:
        return answer