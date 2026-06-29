from flask import Flask, render_template, request, jsonify, Response

from utils.ai import stream_ai
from core.verifier import verify_answer
from core.orchestrator import (
    build_ai_context,
    save_conversation
)

from tools.memory import (
    load_memory,
    save_memory
)

app = Flask(__name__)

messages = load_memory()


@app.route("/")
def home():
    return render_template(
        "index.html",
        current_model={
            "name": "NEXORA Ultra 3.1"
        }
    )


@app.route("/chat/stream", methods=["POST"])
def chat_stream():
    global messages

    data = request.get_json() or {}
    question = data.get("message", "").strip()
    web_enabled = data.get("web_enabled", True)

    if not question:
        return Response("Please enter a message.", mimetype="text/plain")

    context = build_ai_context(
        question=question,
        web_enabled=web_enabled,
        messages=messages
    )

    if context.get("direct_response"):
        return Response(
            context["direct_response"],
            mimetype="text/plain"
        )

    facts = context.get("facts", "")
    ai_messages = context.get("ai_messages", [])
    messages = context.get("messages", messages)

    def generate():
        global messages

        full_answer = ""

        for token in stream_ai(ai_messages):
            full_answer += token
            yield token

        if facts:
            verified_answer = verify_answer(question, facts, full_answer)
            full_answer = verified_answer + "\n\n✅ Verified with available web facts."

        messages = save_conversation(
            messages,
            question,
            full_answer
        )

    return Response(generate(), mimetype="text/plain")


@app.route("/new-chat", methods=["POST"])
def new_chat():
    global messages

    messages["recent"] = []
    save_memory(messages)

    return jsonify({
        "success": True,
        "message": "New chat started."
    })


if __name__ == "__main__":
    app.run(debug=True)