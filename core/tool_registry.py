from tools.calculator import calculate
from tools.web import search_web


TOOLS = {
    "calculator": calculate,
    "web": search_web,
}


def get_tool(tool_name):
    return TOOLS.get(tool_name)