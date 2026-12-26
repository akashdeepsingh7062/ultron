"""Voice input and output."""
import logging
import sys
import time

from . import elevenlabs

TEXT_MODE = "--text" in sys.argv
_engine = None
_recognizer = None

logger = logging.getLogger(__name__)

def speak(text):
    """Print the reply and say it aloud."""
    global _engine
    print(f"Ultron: {text}")
    if TEXT_MODE:
        return
    if elevenlabs.api_key():
        try:
            elevenlabs.say(text)
            return
        except Exception:
            logger.exception("ElevenLabs failed; using the built-in voice")
    try:
        if _engine is None:
            import pyttsx3
            _engine = pyttsx3.init()
            _engine.setProperty("rate", 175)
        _engine.say(text)
        _engine.runAndWait()
    except Exception:
        logger.exception("Speech output failed")


def takeCommand():
    """Return the user's next command in lower case, or "" if nothing was understood."""
    global _recognizer
    if TEXT_MODE:
        return input("You: ").strip().lower()

    import speech_recognition as sr
    first_time = _recognizer is None
    if first_time:
        _recognizer = sr.Recognizer()
        _recognizer.pause_threshold = 0.8  # seconds of silence that end a phrase
    try:
        with sr.Microphone() as source:
            if first_time:
                _recognizer.adjust_for_ambient_noise(source, duration=1)
            print("Listening...")
            audio = _recognizer.listen(source, timeout=5, phrase_time_limit=10)
        query = _recognizer.recognize_google(audio, language="en-IN")
        print(f"You: {query}")
        return query.lower()
    except sr.WaitTimeoutError:
        return ""  # silence
    except sr.UnknownValueError:
        speak("Sorry, I didn't catch that. Please say it again.")
    except sr.RequestError:
        speak("I can't reach the speech service. Please check your internet connection.")
        time.sleep(3)
    return ""


def ask(prompt):
    speak(prompt)
    return takeCommand()
