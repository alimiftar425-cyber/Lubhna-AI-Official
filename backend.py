import os
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return "LUBHNA AI Backend is Running ❤️"

@app.route("/chat", methods=["POST"])
def chat():
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return jsonify({"error": "API key missing"}), 500

    message = request.json.get("message", "").strip()
    if not message:
        return jsonify({"error": "Message is empty"}), 400

    try:
        r = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": "gpt-4o-mini",
                "messages": [
                    {
                        "role": "system",
                        "content": "You are LUBHNA AI, a warm and intelligent companion. Speak Hindi, English or Assamese according to the user."
                    },
                    {"role": "user", "content": message}
                ]
            },
            timeout=60
        )
        data = r.json()

        if r.ok:
            return jsonify({"answer": data["choices"][0]["message"]["content"]})

        return jsonify({"error": data.get("error", {}).get("message", "API error")}), r.status_code

    except Exception:
        return jsonify({"error": "Connection problem. Please try again."}), 500
