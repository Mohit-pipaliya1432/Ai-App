import json
import os
from datetime import datetime

MEMORY_FILE = "storage/memory.json"


def default_memory():
    return {
        "profile": {},
        "facts": [],
        "recent": []
    }


def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return default_memory()

    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        if isinstance(data, list):
            memory = default_memory()
            memory["recent"] = data[-6:]
            return memory

        memory = default_memory()
        memory["profile"] = data.get("profile", {})
        memory["facts"] = data.get("facts", [])
        memory["recent"] = data.get("recent", [])[-6:]

        return memory

    except Exception:
        return default_memory()


def save_memory(memory):
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memory, f, ensure_ascii=False, indent=4)


def add_recent(memory, role, content):
    memory.setdefault("recent", [])

    memory["recent"].append({
        "role": role,
        "content": content,
        "time": datetime.now().isoformat()
    })

    memory["recent"] = memory["recent"][-6:]
    return memory


def add_fact(memory, key, value):
    memory.setdefault("facts", [])

    if not value:
        return memory

    fact_text = f"{key}: {value}"

    existing = [
        fact for fact in memory["facts"]
        if fact.get("key") == key and fact.get("value") == value
    ]

    if not existing:
        memory["facts"].append({
            "key": key,
            "value": value,
            "time": datetime.now().isoformat()
        })

    memory["facts"] = memory["facts"][-20:]
    return memory


def remember_fact(memory, user_message):
    memory.setdefault("profile", {})
    memory.setdefault("facts", [])

    text = user_message.strip()
    lower = text.lower()

    if "my name is" in lower:
        name = text.lower().split("my name is", 1)[1].strip().split()[0]
        memory["profile"]["name"] = name.title()
        add_fact(memory, "name", name.title())

    if "maru name" in lower or "મારું નામ" in text:
        add_fact(memory, "user_statement", text)

    if "i am learning" in lower:
        topic = text.lower().split("i am learning", 1)[1].strip()
        add_fact(memory, "learning", topic)

    if "hu shikhu chu" in lower or "હું શીખું છું" in text:
        add_fact(memory, "learning", text)

    if "my favourite language is" in lower or "my favorite language is" in lower:
        lang = text.split("is", 1)[1].strip()
        memory["profile"]["preferred_language"] = lang
        add_fact(memory, "preferred_language", lang)

    if "gujarati ma jawab" in lower or "ગુજરાતી માં જવાબ" in text:
        memory["profile"]["preferred_language"] = "Gujarati"
        add_fact(memory, "preferred_language", "Gujarati")

    return memory


def build_memory_messages(memory):
    profile = memory.get("profile", {})
    facts = memory.get("facts", [])
    recent = memory.get("recent", [])

    memory_text = ""

    if profile:
        memory_text += "User Profile:\n"
        for key, value in profile.items():
            memory_text += f"- {key}: {value}\n"

    if facts:
        memory_text += "\nImportant Long-Term Facts:\n"
        for fact in facts[-10:]:
            memory_text += f"- {fact.get('key')}: {fact.get('value')}\n"

    messages = []

    if memory_text.strip():
        messages.append({
            "role": "system",
            "content": memory_text
        })

    for item in recent[-6:]:
        role = item.get("role", "user")
        content = item.get("content", "")

        if role in ["user", "assistant"] and content:
            messages.append({
                "role": role,
                "content": content
            })

    return messages