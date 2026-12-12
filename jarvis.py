
conversation_history = []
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





engine = pyttsx3.init("sapi5")
engine.setProperty("rate", 165)
engine.setProperty("volume", 1.0)


def speak(text):
    text = str(text).strip()

    if not text:
        print("Jarvis: No speech text received.", flush=True)
        return

    print("Jarvis:", text, flush=True)

    try:
        engine.say(text)
        engine.runAndWait()
    except Exception as error:
        print("Voice error:", repr(error), flush=True)




def ask_ai(question):
    global conversation_history

    question = str(question).strip()
    if not question:
        speak("I didn't receive a question.")
        return

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: GEMINI_API_KEY is missing.", flush=True)
        speak("My AI key is unavailable. Please check the setup.")
        return

    try:
        print("DEBUG: Connecting to Gemini...", flush=True)

        client = genai.Client(api_key=api_key)

        # Build a plain-text conversation context for Gemini.
        history_lines = []
        for item in conversation_history[-10:]:
            if isinstance(item, dict):
                role = item.get("role", "user")
                parts = item.get("parts", [])
                text_parts = [
                    part.get("text", "")
                    for part in parts
                    if isinstance(part, dict)
                ]
                message = " ".join(text_parts).strip()
                speaker = "Jarvis" if role == "model" else "User"
            else:
                continue

            if message:
                history_lines.append(f"{speaker}: {message}")

        prompt = (
            "You are Jarvis, a helpful voice assistant. "
            "Answer naturally and concisely because your answer "
            "will be spoken aloud.\n\n"
        )

        if history_lines:
            prompt += (
                "Previous conversation:\n"
                + "\n".join(history_lines)
                + "\n\n"
            )

        prompt += f"User: {question}\nJarvis:"

        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt
        )

        answer = (response.text or "").strip()

        if not answer:
            print("DEBUG: Gemini returned an empty answer.", flush=True)
            speak("I couldn't generate an answer.")
            return

        print("Jarvis AI:", answer, flush=True)

        # Store the user question and answer for future context.
        conversation_history.append({
            "role": "user",
            "parts": [{"text": question}]
        })
        conversation_history.append({
            "role": "model",
            "parts": [{"text": answer}]
        })

        # Keep the latest 10 complete messages (5 exchanges).
        conversation_history = conversation_history[-10:]

        print("DEBUG: Sending answer to voice engine...", flush=True)
        speak(answer)
        print("DEBUG: Voice function finished.", flush=True)

    except Exception as error:
        print("Gemini/voice error:", repr(error), flush=True)
        speak("Sorry, I had trouble answering that.")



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
            print("Listening for Hey Jarvis...", flush=True)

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

        print("You said:", command, flush=True)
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
    print("Starting Jarvis...", flush=True)

    try:
        threading.Thread(
            target=check_reminders,
            daemon=True
        ).start()

        speak("Jarvis is online. Say Hey Jarvis to wake me up.")
        print("Jarvis started. Waiting for wake phrase.", flush=True)

        while True:
            try:
                heard = listen()
                print("DEBUG heard:", repr(heard), flush=True)

                if not heard:
                    print("No speech recognized. Listening again.", flush=True)
                    continue

                if "hey jarvis" not in heard:
                    print(
                        "Wake phrase not detected in:",
                        repr(heard),
                        flush=True
                    )
                    continue

                print("Wake phrase detected!", flush=True)

                command = heard.replace("hey jarvis", "", 1).strip()

                if not command:
                    speak("Yes? How can I help?")
                    command = listen()
                    print("DEBUG command:", repr(command), flush=True)

                if command:
                    handle_command(command)
                else:
                    speak("Sorry, I didn't catch that. Please try again.")

            except KeyboardInterrupt:
                speak("Jarvis is shutting down.")
                break

            except Exception as error:
                print("Main loop error:", repr(error), flush=True)
                speak("Something went wrong. Please check the console.")

    except Exception as error:
        print("Startup error:", repr(error), flush=True)


if __name__ == "__main__":
    main()
