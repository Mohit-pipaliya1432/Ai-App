import re
from datetime import datetime


def is_math_expression(text):
    text = text.strip()

    if not any(char.isdigit() for char in text):
        return False

    math_pattern = r"^[0-9\s\+\-\*\/\%\.\(\)xX×]+$"
    return re.match(math_pattern, text) is not None


def get_user_name(memory):
    return memory.get("profile", {}).get("name", "")


def get_preferred_language(memory):
    return memory.get("profile", {}).get("preferred_language", "")


def reply_english(question, memory):
    lower = question.lower()
    preferred = get_preferred_language(memory).lower()

    if preferred == "english":
        return True

    english_markers = [
        "english",
        "what",
        "who",
        "your",
        "my",
        "can you",
        "please"
    ]

    return any(marker in lower for marker in english_markers)


def is_language_preference(text):
    lower = text.lower()

    if "english" in lower and (
        "answer" in lower
        or "ans" in lower
        or "reply" in lower
        or "javab" in lower
        or "jawab" in lower
        or "apo" in lower
        or "aapo" in lower
        or "please" in lower
    ):
        return "English"

    if ("gujarati" in lower or "ગુજરાતી" in lower) and (
        "answer" in lower
        or "ans" in lower
        or "reply" in lower
        or "javab" in lower
        or "jawab" in lower
        or "apo" in lower
        or "aapo" in lower
    ):
        return "Gujarati"

    return ""


def is_user_name_statement(text):
    lower = text.lower()

    if "?" in lower:
        return False

    question_words = ["su", "shu", "what", "kon", "kaun", "શું", "કોણ"]

    if any(word in lower for word in question_words):
        return False

    patterns = [
        r"\bmy\s+name\s+is\b",
        r"\bmaru\s+name\b",
        r"\bmaru\s+naam\b",
        r"\bmaru\s+nam\b",
        r"મારું\s+નામ"
    ]

    return any(re.search(pattern, lower, re.IGNORECASE) for pattern in patterns)


def is_user_name_question(text):
    lower = text.lower()

    if is_user_name_statement(text):
        return False

    user_words = ["maru", "mara", "my", "mane", "hu", "મારું", "હું"]
    name_words = ["name", "naam", "nam", "નામ"]
    question_words = ["su", "shu", "what", "?", "શું"]

    if "hu kon" in lower or "who am i" in lower or "હું કોણ" in lower:
        return True

    return (
        any(word in lower for word in user_words)
        and any(word in lower for word in name_words)
        and any(word in lower for word in question_words)
    )


def is_assistant_name_question(text):
    lower = text.lower()

    assistant_words = [
        "tamaru",
        "taru",
        "tamaaru",
        "your",
        "tu",
        "tame",
        "તારું",
        "તમારું"
    ]

    name_words = ["name", "naam", "nam", "નામ"]

    identity_questions = [
        "tu kon",
        "tame kon",
        "kon chho tu",
        "kon chho tame",
        "who are you",
        "what are you",
        "તું કોણ",
        "તમે કોણ"
    ]

    if any(q in lower for q in identity_questions):
        return True

    return (
        any(word in lower for word in assistant_words)
        and any(word in lower for word in name_words)
    )


def is_permission_to_ask(text):
    lower = text.lower()

    phrases = [
        "ek vat puchhu",
        "ek vaat puchhu",
        "ek vat puchu",
        "ek vaat puchu",
        "can i ask",
        "question puchhu",
        "shu puchhu",
        "વાત પૂછું",
        "પ્રશ્ન પૂછું"
    ]

    return any(phrase in lower for phrase in phrases)


def is_capability_question(text):
    lower = text.lower()

    phrases = [
        "tame su su kari sako",
        "tame shu shu kari sako",
        "tame su kari sako",
        "tame shu kari sako",
        "tu su kari sake",
        "tu shu kari sake",
        "what can you do",
        "what do you do",
        "what are your features",
        "your features",
        "your ability",
        "tamari ability",
        "features",
        "તમે શું કરી શકો",
        "તું શું કરી શકે"
    ]

    return any(phrase in lower for phrase in phrases)


def reason_about_question(question, memory):
    text = question.lower().strip()

    result = {
        "category": "general",
        "needs_web": False,
        "needs_memory": False,
        "needs_calculator": False,
        "direct_answer": None
    }

    language = is_language_preference(text)

    if language:
        result["category"] = "language_preference"

        if language == "English":
            result["direct_answer"] = "Okay, from now on I will answer in English."
        else:
            result["direct_answer"] = "બરાબર, હવે હું તમને ગુજરાતીમાં જવાબ આપીશ."

        return result

    if is_capability_question(text):
        result["category"] = "capability"

        if reply_english(question, memory):
            result["direct_answer"] = (
                "I am NEXORA AI. I can help you with coding, Shopify, Liquid, HTML, CSS, "
                "JavaScript, Python, calculations, step-by-step learning, live web search when needed, "
                "and building your NEXORA AI project."
            )
        else:
            result["direct_answer"] = (
                "Hu NEXORA AI chhu. Hu tamne coding, Shopify, Liquid, HTML, CSS, JavaScript, "
                "Python, calculation, step-by-step learning, live web search ane NEXORA AI project "
                "build karvama help kari saku."
            )

        return result

    if is_permission_to_ask(text):
        result["category"] = "permission"

        if reply_english(question, memory):
            result["direct_answer"] = "Yes, ask me. I am ready to help."
        else:
            result["direct_answer"] = "Ha, pucho. Hu jawab apva ready chhu."

        return result

    if is_user_name_statement(text):
        name = get_user_name(memory)
        result["category"] = "name_update"

        if reply_english(question, memory):
            if name:
                result["direct_answer"] = f"Okay, I will remember your name as {name}."
            else:
                result["direct_answer"] = "Okay, I will remember your name."
        else:
            if name:
                result["direct_answer"] = f"Ok, hu tamaru naam {name} tarike yaad rakhish."
            else:
                result["direct_answer"] = "Ok, hu tamaru naam yaad rakhish."

        return result

    if is_assistant_name_question(text):
        result["category"] = "ai_identity"

        if reply_english(question, memory):
            result["direct_answer"] = "My name is NEXORA AI."
        else:
            result["direct_answer"] = "Maru naam NEXORA AI chhe."

        return result

    if is_user_name_question(text):
        result["category"] = "user_identity"
        result["needs_memory"] = True

        name = get_user_name(memory)

        if reply_english(question, memory):
            if name:
                result["direct_answer"] = f"Your name is {name}."
            else:
                result["direct_answer"] = "I do not know your name yet. Please tell me your name first."
        else:
            if name:
                result["direct_answer"] = f"Tamaru naam {name} chhe."
            else:
                result["direct_answer"] = "Mane tamaru naam haju khabar nathi. Tame tamaru naam kahesho to hu yaad rakhi sakish."

        return result

    followup_words = [
        "yes",
        "ha",
        "haa",
        "ok",
        "okay",
        "ha apo",
        "ha aapo",
        "ha karo",
        "haji",
        "chalo",
        "start",
        "next",
        "continue",
        "done",
        "હા",
        "ચાલો",
        "બરાબર",
        "આગળ",
        "હા કરો"
    ]

    if text in followup_words:
        result["category"] = "followup"
        result["needs_memory"] = True
        return result

    if text in ["time", "current time", "samay", "સમય"]:
        result["category"] = "time"
        result["direct_answer"] = datetime.now().strftime("Current time: %I:%M %p")
        return result

    if text in ["date", "today date", "tarikh", "તારીખ"]:
        result["category"] = "date"
        result["direct_answer"] = datetime.now().strftime("Today's date: %d-%m-%Y")
        return result

    if is_math_expression(text):
        result["category"] = "math"
        result["needs_calculator"] = True
        return result

    weather_words = [
        "weather",
        "wheather",
        "whether",
        "vatavaran",
        "mausam",
        "temperature",
        "rain",
        "forecast",
        "વાતાવરણ",
        "મોસમ",
        "તાપમાન"
    ]

    current_words = [
        "today",
        "now",
        "current",
        "latest",
        "live",
        "news",
        "price",
        "score",
        "stock",
        "market",
        "આજે",
        "હમણાં",
        "તાજા",
        "સમાચાર"
    ]

    code_words = [
        "code",
        "coding",
        "python",
        "javascript",
        "html",
        "css",
        "api",
        "function",
        "section",
        "shopify",
        "liquid",
        "કોડ"
    ]

    if any(word in text for word in weather_words):
        result["category"] = "weather"
        result["needs_web"] = True
        return result

    if any(word in text for word in current_words):
        result["category"] = "current"
        result["needs_web"] = True
        return result

    if any(word in text for word in code_words):
        result["category"] = "code"
        return result

    return result