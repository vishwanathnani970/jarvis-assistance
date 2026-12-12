# Jarvis Voice Assistant

A Windows voice assistant built with Python. Jarvis supports wake-word listening,
spoken responses, reminders, saved memories, basic time/date commands, and
Gemini-powered answers.

## Requirements

- Windows
- Python 3.11
- A working microphone
- A Google Gemini API key

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Set the Gemini API key in PowerShell before starting the assistant:

```powershell
$env:GEMINI_API_KEY="your-api-key"
python jarvis.py
```

Say "Hey Jarvis" to activate the assistant.

## Available Commands

- "Hello"
- "What time is it?"
- "What date is it today?"
- "Remember that ..."
- "Show my memory"
- "Remind me to ... in 60 seconds"
- "Help"
- "Goodbye", "Exit Jarvis", or "Stop Jarvis"
