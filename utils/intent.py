from utils.ai import ask_ai


def detect_intent(question):

    prompt = f"""
You are an AI Intent Classifier.

User Question:
{question}

Reply ONLY one word.

Possible outputs:

general
weather
news
current
price
sports
finance
coding
math
science
travel
health
history

No explanation.
"""

    try:

        result = ask_ai([
            {
                "role": "user",
                "content": prompt
            }
        ])

        return result.lower().strip()

    except:
        return "general"