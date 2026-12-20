import os
import requests
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>LUBHNA AI</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body {
 background:#101525;color:white;font-family:Arial;
 text-align:center;padding:20px;
}
.box {max-width:600px;margin:auto;}
textarea {
 width:95%;height:100px;padding:12px;
 border-radius:10px;font-size:16px;
}
button {
 padding:12px 30px;background:#ff4f91;
 color:white;border:0;border-radius:10px;
 font-size:17px;margin:10px;
}
#answer {
 background:#202b40;padding:15px;
 border-radius:10px;white-space:pre-wrap;
 margin-top:15px;
}
</style>
</head>
<body>
<div class="box">
<h1>❤️ LUBHNA AI ❤️</h1>
<p>Tumhari personal AI companion</p>
<textarea id="message" placeholder="Lubhna se baat karo..."></textarea>
<br>
<button onclick="sendMessage()">Send</button>
<div id="answer"></div>
</div>
<script>
async function sendMessage() {
 const message = document.getElementById("message").value.trim();
 if (!message) return;
 const answer = document.getElementById("answer");
 answer.textContent = "Lubhna soch rahi hai... ❤️";
 try {
   const response = await fetch("/chat", {
     method:"POST",
     headers:{"Content-Type":"application/json"},
     body:JSON.stringify({message})
   });
   const data = await response.json();
   answer.textContent = data.answer || data.reply || data.error || "Reply nahi mila.";
 } catch(e) {
   answer.textContent = "Connection error. Dobara try karo.";
 }
}
</script>
</body>
</html>
"""

@app.after_request
def add_cors(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response

@app.route("/", methods=["GET"])
def home():
    return render_template_string(HTML)

@app.route("/chat", methods=["POST", "OPTIONS"])
def chat():
    if request.method == "OPTIONS":
        return "", 204

    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()

    if not message:
        return jsonify(answer="Message likho ❤️", reply="Message likho ❤️"), 400

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return jsonify(answer="Server par API key configured nahi hai.", reply="Server par API key configured nahi hai."), 503

    try:
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": "Bearer " + api_key,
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

        result = response.json()
        if not response.ok:
            error = result.get("error", {}).get("message", "OpenAI API error")
            return jsonify(answer="API Error: " + str(error), reply="API Error: " + str(error)), 502

        answer = result["choices"][0]["message"]["content"]
        return jsonify(answer=answer, reply=answer)

    except Exception:
        return jsonify(answer="Server connection error. Dobara try karo.", reply="Server connection error. Dobara try karo."), 502

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
