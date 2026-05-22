from flask import Flask, request, jsonify, render_template_string
from groq import Groq
import os
import datetime
import webbrowser
import json
import socket

# 🔐 API KEY
client = Groq(api_key="YOUR_API_KEY")

app = Flask(__name__)

# 🌐 GET IP
def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

# 🧠 MEMORY
MEMORY_FILE = "memory.json"

def load_memory():
    try:
        if os.path.exists(MEMORY_FILE):
            with open(MEMORY_FILE, "r") as f:
                data = f.read().strip()
                if data == "":
                    return []
                return json.loads(data)
    except:
        return []
    return []

def save_memory():
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=4)

memory = load_memory()

# 🧠 AI
def ask_ai(prompt):
    messages = [
        {"role": "system", "content": "You are Jarvis, a powerful AI assistant. Be smart, short, and helpful."}
    ]

    for chat in memory[-10:]:
        messages.append(chat)

    messages.append({"role": "user", "content": prompt})

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=messages
    )

    reply = response.choices[0].message.content

    memory.append({"role": "user", "content": prompt})
    memory.append({"role": "assistant", "content": reply})
    save_memory()

    return reply

# ⚙️ COMMANDS
def handle_command(user):

    if "time" in user:
        return datetime.datetime.now().strftime("%I:%M %p")

    elif "open google" in user:
        webbrowser.open("https://google.com")
        return "Opening Google"

    elif "open youtube" in user:
        webbrowser.open("https://youtube.com")
        return "Opening YouTube"

    elif "open chrome" in user:
        os.system("start chrome")
        return "Opening Chrome"

    elif "open notepad" in user:
        os.system("notepad")
        return "Opening Notepad"

    elif "open" in user:
        path = user.replace("open", "").strip()

        if len(path) == 2 and path[1] == ":":
            path += "\\"

        try:
            os.startfile(path)
            return f"Opening {path}"
        except:
            return "Failed to open path"

    return None

# 🎨 UI
HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Jarvis AI</title>
<style>
body {
    background: #0f172a;
    color: white;
    font-family: Arial;
    text-align: center;
}
input {
    padding: 10px;
    width: 300px;
}
button {
    padding: 10px;
    margin-left: 5px;
}
#chat {
    margin-top: 20px;
}
</style>
</head>

<body>

<h1>🤖 Jarvis AI Control</h1>

<input id="input" placeholder="Type command...">
<button onclick="send()">Send</button>

<div id="chat"></div>

<script>
function speak(text){
    let msg = new SpeechSynthesisUtterance(text);
    speechSynthesis.speak(msg);
}

function send(){
    let input = document.getElementById("input").value;

    fetch("/chat", {
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body: JSON.stringify({message:input})
    })
    .then(res=>res.json())
    .then(data=>{
        document.getElementById("chat").innerHTML += "<p><b>You:</b> "+input+"</p>";
        document.getElementById("chat").innerHTML += "<p><b>Jarvis:</b> "+data.reply+"</p>";
        speak(data.reply);
    });
}
</script>

</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/chat", methods=["POST"])
def chat():
    user = request.json["message"].lower()

    result = handle_command(user)

    if result:
        reply = result
    else:
        reply = ask_ai(user)

    return jsonify({"reply": reply})

# 🚀 RUN
if __name__ == "__main__":
    ip = get_local_ip()
    print(f"🌐 PC: http://127.0.0.1:5000")
    print(f"📱 Mobile: http://{ip}:5000")

    app.run(host="0.0.0.0", port=5000)