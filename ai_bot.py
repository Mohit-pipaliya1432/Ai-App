from openai import OpenAI
from dotenv import load_dotenv
from tavily import TavilyClient
import os
import json

load_dotenv()
tavily = TavilyClient(
    api_key=os.getenv("TAVILY_API_KEY")
)

api_key = os.getenv("GROQ_API_KEY")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

MEMORY_FILE = "memory.json"

if os.path.exists(MEMORY_FILE):
    with open(MEMORY_FILE, "r", encoding="utf-8") as f:
        messages = json.load(f)
else:
    messages = [
    {
        "role": "system",
        "content": """
    You are a helpful AI assistant.

    Always remember information provided by the user.
    Reply in the same language as the user.
    Use conversation history to answer questions about previous messages.

    Only provide Positive View / Negative View / Conclusion when the user asks for analysis, comparison, debate, pros-cons, advantages-disadvantages, or opinions.
    For normal questions, answer normally.
    """
    }
]
def search_web(query):
    try:
        result = tavily.search(
            query=query,
            max_results=3
        )

        text = ""

        for item in result["results"]:
            text += f"""
Title: {item['title']}
Content: {item['content']}

"""

        return text

    except:
        return "No web data available."
print("AI Bot Start Thayo!")
print("Bandh karva mate 'exit' lakho.\n")

while True:

    question = input("Tame: ")

    web_data = search_web(question)
    if question.lower() == "exit":
        print("AI Bot Bandh Thayo.")
        break

    prompt = f"""
        User Question:
        {question}

        Latest Web Information:
        {web_data}

        IMPORTANT:
        - Reply in the same language as the user.
        - Use memory if relevant.
        - Use web information if relevant.
        - Give:
        1. Positive View
        2. Negative View
        3. Final Balanced Conclusion
        """

    messages.append({
        "role": "user",
        "content": prompt
    })

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages
    )

    answer = response.choices[0].message.content

    print("\nAI:\n")
    print(answer)
    print("\n" + "="*50 + "\n")

    messages.append({
        "role": "assistant",
        "content": answer
    })
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(messages, f, ensure_ascii=False, indent=4)