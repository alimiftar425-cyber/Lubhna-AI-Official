
from flask import Flask, render_template_string, request
from dotenv import load_dotenv
import requests
import os

load_dotenv()

app = Flask(__name__)
API_KEY = os.getenv("OPENAI_API_KEY")

HTML = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LUBHNA AI</title>
<style>
body {
background:#101525;color:white;font-family:Arial;
text-align:center;padding:20px;
}
h1 {color:#ff72b6;}
textarea {
width:95%;height:90px;border-radius:12px;padding:10px;
}
button {
background:#ff72b6;padding:14px 35px;
border:0;border-radius:20px;margin:12px;
}
.answer {
background:#222d42;padding:18px;
border-radius:15px;text-align:left;white-space:pre-wrap;
}
</style>
</head>
<body>
<h1>❤️ LUBHNA AI ❤️</h1>
<p>Your Personal AI Companion</p>
<form method="POST">
<textarea name="message" placeholder="Lubhna se baat karo..." required></textarea>
<br>
<button type="submit">SEND</button>
</form>
<div class="answer">{{answer}}</div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    answer = "Hello! Main Lubhna hoon ❤️"

    if request.method == "POST":
        message = request.form.get("message", "").strip()

        if not API_KEY:
            answer = "API key nahi mili. .env file check karo."
        else:
            try:
                response = requests.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {API_KEY}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": "gpt-4o-mini",
                        "messages": [
                            {
                                "role": "system",
                                "content": "You are LUBHNA AI, a warm, intelligent personal AI companion. Speak naturally in Hindi, English or Assamese according to the user's language. Be helpful, caring and honest."
                            },
                            {"role": "user", "content": message}
                        ]
                    },
                    timeout=60
                )

                data = response.json()

                if response.ok:
                    answer = data["choices"][0]["message"]["content"]
                else:
                    answer = "API Error: " + str(data.get("error", {}).get("message", "Unknown error"))

            except Exception as e:
                answer = "Connection error: " + str(e)

    return render_template_string(HTML, answer=answer)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
