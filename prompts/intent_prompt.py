INTENT_PROMPT = """
Analyze the user's question.

Return ONLY JSON.

Example:

{
    "intent":"weather",
    "needs_web":true,
    "search_query":"current weather in Surat"
}

Rules:

Detect:

- weather
- news
- sports
- finance
- coding
- math
- translation
- writing
- health
- travel
- shopping
- education
- general

Correct spelling automatically.

Generate the best search query.

Do not explain anything.
"""