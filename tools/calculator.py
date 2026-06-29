import re


def is_safe_math(expression):
    return re.fullmatch(r"[0-9+\-*/().%\s]+", expression) is not None


def calculate(expression):
    try:
        expression = expression.replace("%", "/100")

        if not is_safe_math(expression):
            return "Invalid calculation."

        result = eval(expression, {"__builtins__": None}, {})

        return str(result)

    except Exception:
        return "Calculation error."