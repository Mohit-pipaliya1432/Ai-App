from core.tool_registry import get_tool


def execute_tools(question, analysis):
    result = {
        "calculator_result": None,
        "web_data": ""
    }

    intent = analysis.get("intent", "general")
    needs_web = analysis.get("needs_web", False)
    search_query = analysis.get("search_query") or question

    if intent == "math":
        calculator = get_tool("calculator")

        if calculator:
            result["calculator_result"] = calculator(question)

        return result

    if needs_web:
        web = get_tool("web")

        if web:
            result["web_data"] = web(search_query)

    return result