from utils.ai import ask_ai
import json


def plan_tools(question):

    prompt = f"""
You are an AI Tool Planner.

User:

{question}

Available tools:

1. web
2. calculator
3. memory

Return ONLY valid JSON.

Example:

{{
 "tools":[
     "web",
     "memory"
 ]
}}

Rules:

Use calculator only if actual calculation is needed.

Use web only if live/current/latest information is needed.

Use memory only if previous conversation is needed.

Never explain.

Return JSON only.
"""

    try:

        result = ask_ai([
            {
                "role": "user",
                "content": prompt
            }
        ])

        start = result.find("{")
        end = result.rfind("}") + 1

        return json.loads(result[start:end])

    except:

        return {
            "tools":[]
        }