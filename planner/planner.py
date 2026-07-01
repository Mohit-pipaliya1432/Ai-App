def create_plan(question, reason):
    plan = {
        "use_direct_answer": False,
        "use_calculator": False,
        "use_web": False,
        "use_memory": False,
        "use_ai": True,
        "answer_style": "normal"
    }

    if reason.get("direct_answer"):
        plan["use_direct_answer"] = True
        plan["use_ai"] = False
        return plan

    if reason.get("needs_calculator"):
        plan["use_calculator"] = True
        plan["use_ai"] = False
        plan["answer_style"] = "calculation"
        return plan

    if reason.get("needs_web"):
        plan["use_web"] = True
        plan["use_ai"] = True
        plan["answer_style"] = "verified"
        return plan

    if reason.get("needs_memory"):
        plan["use_memory"] = True
        plan["use_ai"] = True
        return plan

    if reason.get("category") == "code":
        plan["use_ai"] = True
        plan["answer_style"] = "code"

    return plan