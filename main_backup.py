from groq import Groq
import datetime
import os
import pyttsx3
import speech_recognition as sr
import webbrowser
import json

# 🔐 API
client = Groq(api_key="YOUR_API_KEY")

# 📂 SAFE FOLDER
BASE_DIR = r"C:\Users\Administrator\Desktop\jarvis-data"
if not os.path.exists(BASE_DIR):
    os.makedirs(BASE_DIR)

# 🧠 MEMORY FILE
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

# 🔊 SPEAK
def speak(text):
    print("Jarvis:", text)
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 170)
        engine.setProperty('volume', 1.0)
        engine.say(text)
        engine.runAndWait()
        engine.stop()
    except:
        pass

# 🎤 LISTEN
def listen():
    r = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=1)
            audio = r.listen(source, timeout=3)
            command = r.recognize_google(audio)
            print("You (voice):", command)
            return command.lower()
    except:
        return input("You: ").lower()

# 🧠 AI
def ask_ai(prompt):
    messages = [
        {"role": "system", "content": "You are Jarvis, a smart AI assistant. Be short and helpful."}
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

# ⏰ TIME
def get_time():
    return datetime.datetime.now().strftime("%I:%M %p")

# 🖥 APPS
def open_notepad():
    os.system("notepad")

def open_chrome():
    os.system("start chrome")

# 🌐 WEB
def open_google():
    webbrowser.open("https://www.google.com")

def open_youtube():
    webbrowser.open("https://www.youtube.com")

def search_google(query):
    webbrowser.open(f"https://www.google.com/search?q={query}")

def search_youtube(query):
    webbrowser.open(f"https://www.youtube.com/results?search_query={query}")

# 📂 FILE SYSTEM (SAFE AREA)
def list_files():
    files = os.listdir(BASE_DIR)
    return ", ".join(files) if files else "Folder is empty"

def create_file(filename):
    path = os.path.join(BASE_DIR, filename)
    with open(path, "w") as f:
        f.write("Created by Jarvis")
    return f"{filename} created"

def read_file(filename):
    path = os.path.join(BASE_DIR, filename)
    if not os.path.exists(path):
        return "File not found"
    with open(path, "r") as f:
        return f.read()

def delete_file(filename):
    path = os.path.join(BASE_DIR, filename)
    if os.path.exists(path):
        os.remove(path)
        return f"{filename} deleted"
    return "File not found"

# 🚀 OPEN PATH
def open_path(path):
    try:
        os.startfile(path)
        return f"Opening {path}"
    except:
        return "Failed to open path"

# 📂 REAL DRIVE LIST
def list_drive(path):
    try:
        items = os.listdir(path)
        if not items:
            return "Drive is empty"

        result = "Folders and files:\n"
        for item in items:
            result += f"- {item}\n"

        return result
    except:
        return "Unable to access drive"

# 🧠 COMMAND HANDLER
def handle_command(user):

    # ⏰ TIME
    if "time" in user:
        return f"Current time is {get_time()}"

    # 📂 LIST DRIVE (REAL)
    elif "which folders" in user or "show files" in user or "list files" in user:

        if "f:" in user:
            return list_drive("F:\\")
        elif "c:" in user:
            return list_drive("C:\\")

        return "Please specify drive like F or C"

    # 🖥 APPS
    elif "open notepad" in user:
        open_notepad()
        return "Opening Notepad"

    elif "open chrome" in user:
        open_chrome()
        return "Opening Chrome"

    # 🌐 WEB
    elif "open google" in user:
        open_google()
        return "Opening Google"

    elif "open youtube" in user:
        open_youtube()
        return "Opening YouTube"

    elif "search google" in user:
        query = user.replace("search google", "").strip()
        search_google(query)
        return f"Searching Google for {query}"

    elif "search youtube" in user:
        query = user.replace("search youtube", "").strip()
        search_youtube(query)
        return f"Searching YouTube for {query}"

    # 📂 SAFE FILE AREA
    elif "create file" in user:
        name = user.replace("create file", "").strip()
        return create_file(name)

    elif "read file" in user:
        name = user.replace("read file", "").strip()
        return read_file(name)

    elif "delete file" in user:
        name = user.replace("delete file", "").strip()
        return delete_file(name)

    # 🔥 OPEN ANY PATH (FIXED)
    elif user.startswith("open "):
        path = user.replace("open ", "").strip()

        # fix F: → F:\
        if len(path) == 2 and path[1] == ":":
            path += "\\"

        return open_path(path)

    elif "your name" in user:
        return "I am Jarvis, your AI assistant."

    return None

# 🤖 MAIN
def jarvis():
    speak("Jarvis online and ready")

    while True:
        user = listen()

        if "exit" in user:
            speak("Shutting down. Goodbye Raj")
            break

        result = handle_command(user)

        if result:
            speak(result)
        else:
            reply = ask_ai(user)
            speak(reply)

jarvis()