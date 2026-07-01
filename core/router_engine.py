from core.tool_registry import get_tool


def execute_tools(question, analysis, web_enabled=True):
    """
    Dynamic Tool Router

    Input:
    - question: user message
    - analysis: AI intent analysis
    - web_enabled: UI web toggle

    Output:
    - tool results dictionary
    """

    result = {
        "tool_used": None,
        "calculator_result": None,
        "web_data": "",
        "error": None
    }

    intent = analysis.get("intent", "general")
    needs_web = analysis.get("needs_web", False)
    search_query = analysis.get("search_query") or question

    if intent == "math":
        calculator = get_tool("calculator")

        if not calculator:
            result["error"] = "Calculator tool not found."
            return result

        result["tool_used"] = "calculator"
        result["calculator_result"] = calculator(question)
        return result

    if web_enabled and needs_web:
        web = get_tool("web")

        if not web:
            result["error"] = "Web tool not found."
            return result

        result["tool_used"] = "web"
        result["web_data"] = web(search_query)
        return result

    return result