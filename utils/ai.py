import json
from models.groq import ask_ai, stream_ai
from prompts.intent_prompt import INTENT_PROMPT
from prompts.facts_prompt import FACT_PROMPT
from config import (
    INTENT_TEMPERATURE,
    INTENT_MAX_TOKENS,
    FACT_TEMPERATURE,
    FACT_MAX_TOKENS
)


def analyze_question(question):
    prompt = f"""
{INTENT_PROMPT}

User message:
{question}

Return JSON format:
{{
  "needs_web": true or false,
  "search_query": "clear English search query for web search",
  "language": "Gujarati/Hindi/English/Other",
  "intent": "weather/news/finance/sports/code/learning/math/general/other"
}}
"""

    try:
        text = ask_ai(
            [{"role": "user", "content": prompt}],
            temperature=INTENT_TEMPERATURE,
            max_tokens=INTENT_MAX_TOKENS
        )

        start = text.find("{")
        end = text.rfind("}") + 1

        return json.loads(text[start:end])

    except Exception:
        return {
            "needs_web": False,
            "search_query": question,
            "language": "Other",
            "intent": "general"
        }


def extract_facts(question, web_data):
    if not web_data or not web_data.strip():
        return ""

    prompt = f"""
{FACT_PROMPT}

User question:
{question}

Web data:
{web_data}
"""

    try:
        return ask_ai(
            [{"role": "user", "content": prompt}],
            temperature=FACT_TEMPERATURE,
            max_tokens=FACT_MAX_TOKENS
        ).strip()

    except Exception:
        return ""