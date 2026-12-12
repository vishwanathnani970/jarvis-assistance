
import datetime
import json
import os
import threading
import time
import pyttsx3
import speech_recognition as sr
from google import genai

MEMORY_FILE = "jarvis_memory.json"
REMINDERS_FILE = "jarvis_reminders.json"




engine = pyttsx3.init('sapi5')
engine.setProperty('rate', 175)
engine.setProperty('volume', 1.0)

for voice in engine.getProperty('voices'):
    if 'DAVID' in voice.id.upper():
        engine.setProperty('voice', voice.id)
        break



def speak(text):
    print("Jarvis:", text)
    try:
        engine.stop()
        engine.say(str(text))
        engine.runAndWait()
    except Exception as error:
        print("Speech error:", repr(error))


def ask_ai(question):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        speak("My AI key is unavailable. Please check the setup.")
        return

    try:
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=question
        )

        answer = response.text

        if answer:
            speak(answer)
        else:
            speak("I couldn't generate an answer.")

    except Exception as error:
        print("Gemini error:", repr(error))
        speak("I couldn't connect to my AI brain.")


def load_json(filename):
    if os.path.exists(filename):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []
    return []


def save_json(filename, data):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def remember(note):
    memory = load_json(MEMORY_FILE)
    memory.append({
        "note": note,
        "saved_at": datetime.datetime.now().isoformat()
    })
    save_json(MEMORY_FILE, memory)
    speak("I have saved that in my memory.")


def show_memory():
    memory = load_json(MEMORY_FILE)

    if not memory:
        speak("I don't have any saved memories yet.")
        return

    speak("Here are your latest memories.")
    for item in memory[-10:]:
        speak(item["note"])


def add_reminder(task, seconds):
    reminders = load_json(REMINDERS_FILE)

    reminder = {
        "task": task,
        "due": (datetime.datetime.now()
                + datetime.timedelta(seconds=seconds)).isoformat()
    }

    reminders.append(reminder)
    save_json(REMINDERS_FILE, reminders)
    speak("Reminder saved successfully.")


def check_reminders():
    while True:
        reminders = load_json(REMINDERS_FILE)
        remaining = []
        now = datetime.datetime.now()

        for reminder in reminders:
            due = datetime.datetime.fromisoformat(reminder["due"])

            if now >= due:
                speak("Reminder: " + reminder["task"])
            else:
                remaining.append(reminder)

        save_json(REMINDERS_FILE, remaining)
        time.sleep(5)



def listen():
    recognizer = sr.Recognizer()
    recognizer.pause_threshold = 0.8

    try:
        with sr.Microphone() as source:
            print("Listening for Hey Jarvis...")

            recognizer.adjust_for_ambient_noise(
                source, duration=0.5
            )

            audio = recognizer.listen(
                source,
                timeout=None,
                phrase_time_limit=8
            )

        command = recognizer.recognize_google(
            audio, language="en-IN"
        ).lower()

        print("You said:", command)
        return command

    except sr.UnknownValueError:
        return ""

    except sr.RequestError as error:
        print("Speech recognition error:", error)
        return ""

    except Exception as error:
        print("Microphone error:", error)
        return ""



def handle_command(command):
    if not command:
        return

    print("You:", command)

    if "hello" in command:
        speak("Hello! I am Jarvis. How can I help you?")

    elif command.startswith("remember that "):
        remember(command.replace("remember that ", "", 1))

    elif "show my memory" in command or "read my notes" in command:
        show_memory()

    elif "what time" in command:
        speak(datetime.datetime.now().strftime("It is %I:%M %p"))

    elif "what date" in command or "today's date" in command:
        speak(datetime.datetime.now().strftime("%A, %d %B %Y"))

    elif "remind me to " in command:
        task = command.split("remind me to ", 1)[1]

        # Example: "remind me to study in 60 seconds"
        import re
        match = re.search(r"\bin (\d+) seconds?\b", task)

        if match:
            seconds = int(match.group(1))
            task = task[:match.start()].strip()
            add_reminder(task, seconds)
        else:
            speak(
                "For now, specify seconds. "
                "For example, remind me to study in 60 seconds."
            )

    elif command in ("stop jarvis", "exit jarvis", "goodbye"):
        speak("Goodbye. See you soon.")
        raise SystemExit

    elif "help" in command:
        speak(
            "You can ask for the time or date, save a memory, "
            "read notes, or set a reminder in seconds."
        )


    else:
        ask_ai(command)


def main():
    threading.Thread(
        target=check_reminders,
        daemon=True
    ).start()

    speak("Jarvis is online. Say hello or ask me for help.")

    while True:
        try:
            command = listen()
            handle_command(command)
        except KeyboardInterrupt:
            speak("Jarvis is shutting down.")
            break



if __name__ == "__main__":
    speak("This is a test of Jarvis speech.")
    main()
