from tools.memory import load_memory, remember_fact, save_memory
from brain.reasoning import reason_about_question
from planner.planner import create_plan


def test_question(question):
    memory = load_memory()

    memory = remember_fact(memory, question)
    save_memory(memory)

    reason = reason_about_question(question, memory)
    plan = create_plan(question, reason)

    print("\n--------------------------------")
    print("QUESTION:", question)
    print("REASON:", reason)
    print("PLAN:", plan)
    print("--------------------------------")


tests = [
    "tame mane badha ans english ma apo",
    "tame su su kari sako?",
    "maru name mohit chhe",
    "maru name su chhe?",
    "tamaru name su chhe?",
    "what is your name?",
    "15445+5656",
    "surat weather today",
    "ek vat puchhu ??",
    "ha apo"
]


for q in tests:
    test_question(q)