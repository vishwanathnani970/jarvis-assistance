
import speech_recognition as sr

r = sr.Recognizer()
r.energy_threshold = 250
r.dynamic_energy_threshold = True
r.pause_threshold = 1.2

try:
    with sr.Microphone() as source:
        print("Stay quiet for 2 seconds...")
        r.adjust_for_ambient_noise(source, duration=2)

        print("Microphone threshold:", r.energy_threshold)
        print("Speak loudly and clearly: Hello Jarvis, what time is it?")
        audio = r.listen(source, timeout=10, phrase_time_limit=7)

    print("Audio captured. Checking speech...")
    print("Recognized:", r.recognize_google(audio, language="en-IN"))

except sr.WaitTimeoutError:
    print("No speech detected.")
except sr.UnknownValueError:
    print("Speech was recorded, but not understood.")
except sr.RequestError as e:
    print("Recognition or internet error:", e)
except Exception as e:
    print("Error:", repr(e))


