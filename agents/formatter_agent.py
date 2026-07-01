def format_direct_answer(question, answer_type, result):
    if answer_type == "calculator":
        return f"{question} = {result}"

    if answer_type == "identity":
        return result

    if answer_type == "memory":
        return result

    return str(result)