from tavily import TavilyClient
from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("TAVILY_API_KEY")

tavily = TavilyClient(api_key=api_key)


def search_web(query):
    try:
        if not api_key:
            return "Web search error: TAVILY_API_KEY is missing."

        clean_query = query.strip()

        result = tavily.search(
            query=clean_query,
            search_depth="advanced",
            topic="general",
            max_results=5,
            include_answer=True,
            include_raw_content=False
        )

        text_parts = []

        answer = result.get("answer")
        if answer:
            text_parts.append(f"Direct Answer:\n{answer}")

        for index, item in enumerate(result.get("results", []), start=1):
            title = item.get("title", "").strip()
            url = item.get("url", "").strip()
            content = item.get("content", "").strip()

            if not content:
                continue

            text_parts.append(
                f"""
Source {index}
Title: {title}
URL: {url}
Content: {content[:800]}
"""
            )

        if not text_parts:
            return "No verified live web information found."

        return "\n\n".join(text_parts).strip()

    except Exception as e:
        return f"Web search error: {str(e)}"