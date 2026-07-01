def route_tools(intent):

    if intent in [
        "weather",
        "news",
        "sports",
        "finance",
        "price",
        "current"
    ]:
        return {
            "web": True,
            "memory": False,
            "calculator": False
        }

    if intent == "math":
        return {
            "web": False,
            "memory": False,
            "calculator": True
        }

    return {
        "web": False,
        "memory": True,
        "calculator": False
    }