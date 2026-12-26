# Ultron: Voice-Activated AI Chatbot

## Setup (Python 3.8 or above)

    python -m venv venv
    venv\Scripts\activate          # Windows
    source venv/bin/activate       # macOS / Linux
    pip install -r requirements.txt

If PyAudio or speech output fails:
- Linux: `sudo apt install portaudio19-dev python3-dev espeak`
- macOS: `brew install portaudio`

`webbrowser`, `datetime`, `time`, `os`, `ctypes` and `subprocess` come with Python and need no installation.

## Run

    python -m chatbot              # voice mode
    python -m chatbot --text     # type commands (no microphone needed)
    python -m unittest -v           # tests

Voice recognition uses Google's web service, so it needs internet. Audio you speak is sent to that service.

## Commands

| Say | Result |
|---|---|
| open google / youtube / github / wikipedia / gmail | Opens the site |
| search for python tutorials | Google search |
| search wikipedia for India / who is Alan Turing | Reads a short summary |
| what is the time / what is the date | Tells time or date |
| take a note ... / read my notes | Personal notes |
| add ... to my to do list / remove ... from my to do list / read my to do list | To-do list |
| remind me to drink water in 5 minutes | Reminder (while the bot is running) |
| call me Priya | Saves your name for greetings |
| add a command | Teach a phrase that opens a website |
| take a photo | Saves a webcam picture |
| lock / shutdown / restart | System control (shutdown and restart ask for "yes") |
| hello, how are you, help | Small talk and help |
| exit | Quit |

## Design
- `takeCommand()` listens, `handle()` matches the command, `speak()` replies, `wishMe()` greets.
- `pause_threshold` is 0.8 s. Lower it for faster replies; raise it if you get cut off.
- Commands are matched with rules (regular expressions), not a trained language model.
- Preferences, to-dos, reminders and custom commands are stored in `user_data.json`.

## Project structure

    chatbot/__main__.py   start-up and main loop
    chatbot/speech.py     speak(), takeCommand()
    chatbot/commands.py   wishMe(), command matching
    chatbot/actions.py    web, Wikipedia, power, camera
    chatbot/storage.py    saved data
    tests/                automated tests

Errors are logged to `chatbot.log`.

## Limitations
- Rule-based command matching; no trained language model.
- Reminders fire only while the program is running.
- English only.

## ElevenLabs voice (optional)
Put your ElevenLabs API key in a file named `elevenlabs_key.txt` in this folder. Never share or upload that file.
Without a key, or if the request fails, Ultron uses the built-in voice. Errors are written to `chatbot.log`.
The text of each reply is sent to ElevenLabs.

## AI answers (Groq)
Questions that match no command are sent to Groq. The key is read from `groq_key.txt` or `GROQ_API_KEY`. Delete the key file before sharing this folder.
