import json
import os
import re
from datetime import datetime

MEMORY_FILE = "storage/memory.json"


def default_memory():
    return {
        "profile": {
            "name": "",
            "preferred_language": "",
            "country": ""
        },
        "preferences": {
            "reply_style": "simple",
            "tone": "helpful"
        },
        "projects": [],
        "skills": [],
        "facts": [],
        "conversation_summary": "",
        "recent": []
    }


def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return default_memory()

    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        memory = default_memory()

        if isinstance(data, list):
            memory["recent"] = data[-8:]
            return memory

        memory["profile"].update(data.get("profile", {}))
        memory["preferences"].update(data.get("preferences", {}))
        memory["projects"] = data.get("projects", [])
        memory["skills"] = data.get("skills", [])
        memory["facts"] = data.get("facts", [])
        memory["conversation_summary"] = data.get("conversation_summary", "")
        memory["recent"] = data.get("recent", [])[-8:]

        return memory

    except Exception:
        return default_memory()


def save_memory(memory):
    os.makedirs("storage", exist_ok=True)

    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memory, f, ensure_ascii=False, indent=4)


def add_recent(memory, role, content):
    memory.setdefault("recent", [])

    memory["recent"].append({
        "role": role,
        "content": content,
        "time": datetime.now().isoformat()
    })

    memory["recent"] = memory["recent"][-8:]
    return memory


def add_fact(memory, key, value):
    memory.setdefault("facts", [])

    if not value:
        return memory

    exists = [
        fact for fact in memory["facts"]
        if fact.get("key") == key and fact.get("value") == value
    ]

    if not exists:
        memory["facts"].append({
            "key": key,
            "value": value,
            "time": datetime.now().isoformat()
        })

    memory["facts"] = memory["facts"][-30:]
    return memory


def add_project(memory, project_name):
    memory.setdefault("projects", [])

    if project_name and project_name not in memory["projects"]:
        memory["projects"].append(project_name)

    memory["projects"] = memory["projects"][-10:]
    return memory


def add_skill(memory, skill_name):
    memory.setdefault("skills", [])

    if skill_name and skill_name not in memory["skills"]:
        memory["skills"].append(skill_name)

    memory["skills"] = memory["skills"][-20:]
    return memory


def last_assistant_asked_name(memory):
    recent = memory.get("recent", [])

    for item in reversed(recent[-4:]):
        role = item.get("role", "")
        content = item.get("content", "").lower()

        if role == "assistant":
            name_ask_words = [
                "tamaru name",
                "tamaru naam",
                "your name",
                "naam su",
                "name su",
                "naam kahesho",
                "name kahesho",
                "તમારું નામ"
            ]

            if any(word in content for word in name_ask_words):
                return True

    return False


def is_single_name_reply(text):
    clean = text.strip().lower()
    clean = re.sub(r"[^\w\s]", "", clean)

    blocked = [
        "yes", "no", "ha", "haa", "ok", "okay",
        "su", "shu", "what", "kon", "kaun",
        "name", "naam", "chhe", "che"
    ]

    if clean in blocked:
        return False

    return re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]{1,30}", clean) is not None


def is_name_question(text):
    lower = text.lower()

    name_words = ["name", "naam", "nam", "નામ"]
    question_words = ["su", "shu", "what", "which", "kon", "kaun", "?", "શું", "કોણ"]

    has_name = any(word in lower for word in name_words)
    has_question = any(word in lower for word in question_words)

    return has_name and has_question


def extract_user_name(text, memory=None):
    clean = text.strip()
    lower = clean.lower()

    if is_name_question(clean):
        return ""

    patterns = [
        r"\bmy\s+name\s+is\s+([a-zA-Z][a-zA-Z0-9_-]*)\b",
        r"\bmaru\s+name\s+is\s+([a-zA-Z][a-zA-Z0-9_-]*)\b",
        r"\bmaru\s+naam\s+is\s+([a-zA-Z][a-zA-Z0-9_-]*)\b",
        r"\bmaru\s+name\s+([a-zA-Z][a-zA-Z0-9_-]*)\s*(chhe|che|chhu|chu)?\b",
        r"\bmaru\s+naam\s+([a-zA-Z][a-zA-Z0-9_-]*)\s*(chhe|che|chhu|chu)?\b",
        r"\bmaru\s+nam\s+([a-zA-Z][a-zA-Z0-9_-]*)\s*(chhe|che|chhu|chu)?\b",
        r"મારું\s+નામ\s+([^\s\?]+)"
    ]

    blocked_names = [
        "su", "shu", "what", "which", "kon", "kaun",
        "chhe", "che", "છે", "name", "naam"
    ]

    for pattern in patterns:
        match = re.search(pattern, lower, re.IGNORECASE)

        if match:
            name = match.group(1).strip()
            name = re.sub(r"(chhe|che|chhu|chu|છે)$", "", name, flags=re.IGNORECASE).strip()

            if not name or name.lower() in blocked_names:
                return ""

            return name.title()

    if memory and last_assistant_asked_name(memory) and is_single_name_reply(text):
        return text.strip().title()

    return ""


def remember_fact(memory, user_message):
    text = user_message.strip()
    lower = text.lower()

    memory.setdefault("profile", {})
    memory.setdefault("preferences", {})
    memory.setdefault("facts", [])
    memory.setdefault("projects", [])
    memory.setdefault("skills", [])

    name = extract_user_name(text, memory)

    if name:
        memory["profile"]["name"] = name
        add_fact(memory, "user_name", name)

    if "i am learning" in lower:
        topic = text.split("i am learning", 1)[1].strip()
        add_skill(memory, topic)
        add_fact(memory, "learning", topic)

    if "hu shikhu chu" in lower or "હું શીખું છું" in text:
        add_skill(memory, text)
        add_fact(memory, "learning", text)

    if "shopify" in lower:
        add_skill(memory, "Shopify")
        add_fact(memory, "interest", "Shopify")

    if "python" in lower:
        add_skill(memory, "Python")
        add_fact(memory, "interest", "Python")

    if "nexora" in lower or "ai banav" in lower or "ai build" in lower:
        add_project(memory, "NEXORA AI")
        add_fact(memory, "project", "NEXORA AI")

    if "gujarati ma jawab" in lower or "ગુજરાતી માં જવાબ" in text:
        memory["profile"]["preferred_language"] = "Gujarati"
        add_fact(memory, "preferred_language", "Gujarati")

    if "english please" in lower or "english ma" in lower:
        memory["profile"]["preferred_language"] = "English"
        add_fact(memory, "preferred_language", "English")

    if "simple answer" in lower or "short answer" in lower or "short ma" in lower:
        memory["preferences"]["reply_style"] = "short and simple"
    
    if "english" in lower and (
        "answer" in lower
        or "ans" in lower
        or "reply" in lower
        or "javab" in lower
        or "jawab" in lower
        or "apo" in lower
        or "aapo" in lower
    ):
        memory["profile"]["preferred_language"] = "English"
        add_fact(memory, "preferred_language", "English")

    if ("gujarati" in lower or "ગુજરાતી" in lower) and (
        "answer" in lower
        or "ans" in lower
        or "reply" in lower
        or "javab" in lower
        or "jawab" in lower
        or "apo" in lower
        or "aapo" in lower
    ):
        memory["profile"]["preferred_language"] = "Gujarati"
        add_fact(memory, "preferred_language", "Gujarati")

    return memory


def build_memory_messages(memory):
    profile = memory.get("profile", {})
    preferences = memory.get("preferences", {})
    projects = memory.get("projects", [])
    skills = memory.get("skills", [])
    facts = memory.get("facts", [])
    summary = memory.get("conversation_summary", "")

    memory_text = """
========== USER MEMORY ==========
Everything below belongs ONLY to the HUMAN USER.
This is NOT NEXORA AI's identity.

Critical Rules:
- User profile belongs to the human user.
- Never use the user's name as NEXORA's name.
- NEXORA AI's name is always NEXORA AI.
- If asked "your/tamaru/taru name", answer NEXORA AI.
- If asked "my/maru/hu name", answer from USER MEMORY.
"""

    name = profile.get("name", "")
    language = profile.get("preferred_language", "")
    country = profile.get("country", "")

    memory_text += "\nUser Profile:\n"

    if name:
        memory_text += f"- Human user's name: {name}\n"
    else:
        memory_text += "- Human user's name: Unknown\n"

    if language:
        memory_text += f"- Human user's preferred language: {language}\n"

    if country:
        memory_text += f"- Human user's country: {country}\n"

    if preferences:
        memory_text += "\nUser Preferences:\n"
        for key, value in preferences.items():
            if value:
                memory_text += f"- {key}: {value}\n"

    if projects:
        memory_text += "\nUser Projects:\n"
        for project in projects[-5:]:
            memory_text += f"- {project}\n"

    if skills:
        memory_text += "\nUser Skills / Learning:\n"
        for skill in skills[-10:]:
            memory_text += f"- {skill}\n"

    if facts:
        memory_text += "\nUser Facts:\n"
        for fact in facts[-10:]:
            memory_text += f"- {fact.get('key')}: {fact.get('value')}\n"

    if summary:
        memory_text += f"\nConversation Summary:\n{summary}\n"

    memory_text += """
========== END USER MEMORY ==========
"""

    return [
        {
            "role": "system",
            "content": memory_text
        }
    ]


def get_recent_context(memory, limit=6):
    recent = memory.get("recent", [])[-limit:]
    text = ""

    for item in recent:
        role = item.get("role", "")
        content = item.get("content", "")

        if role and content:
            text += f"{role}: {content}\n"

    return text.strip()