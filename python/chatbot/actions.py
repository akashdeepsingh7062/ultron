"""Web, Wikipedia, power and camera actions."""
import ctypes
import datetime
import json
import logging
import platform
import re
import subprocess
import urllib.parse
import urllib.request
import webbrowser

from . import speech

logger = logging.getLogger(__name__)

USER_AGENT = "VoiceChatbotStudentProject/1.0 (educational use)"


POWER = {
    "Windows": {"shutdown": ["shutdown", "/s", "/t", "10"], "restart": ["shutdown", "/r", "/t", "10"]},
    "Linux": {"shutdown": ["systemctl", "poweroff"], "restart": ["systemctl", "reboot"],
              "lock": ["loginctl", "lock-session"]},
    "Darwin": {"shutdown": ["osascript", "-e", 'tell app "System Events" to shut down'],
               "restart": ["osascript", "-e", 'tell app "System Events" to restart'],
               "lock": ["pmset", "displaysleepnow"]},
}


def open_url(url):
    if not webbrowser.open(url):
        speech.speak("I couldn't open the browser.")


def wikipedia_summary(topic):
    try:
        import wikipediaapi
        # Find the closest page title first, so lower-case speech still matches.
        params = urllib.parse.urlencode(
            {"action": "opensearch", "search": topic, "limit": 1, "format": "json"})
        request = urllib.request.Request(
            f"https://en.wikipedia.org/w/api.php?{params}", headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(request, timeout=10) as response:
            titles = json.load(response)[1]
        if not titles:
            speech.speak(f"I found nothing on Wikipedia about {topic}.")
            return
        page = wikipediaapi.Wikipedia(user_agent=USER_AGENT, language="en").page(titles[0])
        sentences = re.split(r"(?<=[.!?])\s+", page.summary)
        speech.speak(" ".join(sentences[:2]))
    except Exception:
        logger.exception("Wikipedia failed")
        speech.speak("Sorry, I couldn't get that from Wikipedia.")


def power_action(action):
    system = platform.system()
    if action != "lock" and speech.ask(f"Are you sure you want to {action}? Say yes to confirm.") != "yes":
        speech.speak("Cancelled.")
        return
    try:
        if action == "lock" and system == "Windows":
            ctypes.windll.user32.LockWorkStation()
        else:
            subprocess.run(POWER[system][action], check=True)
    except (KeyError, OSError, subprocess.CalledProcessError):
        speech.speak(f"I couldn't {action} this computer.")


def take_photo():
    try:
        import cv2
    except ImportError:
        speech.speak("Please install opencv-python to take photos.")
        return
    camera = cv2.VideoCapture(0)
    try:
        for _ in range(10):  # let the exposure settle
            ok, frame = camera.read()
        filename = f"photo_{datetime.datetime.now():%Y%m%d_%H%M%S}.jpg"
        if ok and cv2.imwrite(filename, frame):
            speech.speak(f"Photo saved as {filename}.")
        else:
            speech.speak("I couldn't access the camera.")
    finally:
        camera.release()
