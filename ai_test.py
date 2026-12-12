

import os
from google import genai

api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
    print("API key not found.")
    raise SystemExit(1)

print("API key found. Connecting to Gemini...")

try:
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents="Introduce yourself as Jarvis in one sentence."
    )
    print("\nJarvis AI:", response.text)
except Exception as error:
    print("\nGemini error:", error)
