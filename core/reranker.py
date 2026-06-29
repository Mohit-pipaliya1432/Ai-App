from utils.ai import ask_ai


def rerank_results(question, web_data):
    if not web_data or not web_data.strip():
        return "No verified web information found."

    if "error" in web_data.lower():
        return web_data

    prompt = f"""
You are a Search Result Evaluator.

User Question:
{question}

Search Results:
{web_data}

Instructions:
- Keep ONLY information that directly answers the user's question.
- Remove advertisements.
- Remove duplicate information.
- Remove unrelated data.
- Remove old or unclear information.
- Remove opinions and speculation.
- Keep important numbers, dates, locations, prices, temperatures, and units exactly as given.
- If sources conflict, mention the conflict.
- Do not invent anything.
- Return ONLY cleaned useful facts.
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
        return web_data