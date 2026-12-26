"""Matches what the user said to an action."""
import datetime
import random
import re
import time
import urllib.parse

from . import actions, ai, speech, storage


SITES = {"google": "https://www.google.com", "youtube": "https://www.youtube.com",
         "github": "https://github.com", "wikipedia": "https://www.wikipedia.org",
         "gmail": "https://mail.google.com"}


def wishMe(name=""):
    """Greet the user according to the time of day."""
    hour = datetime.datetime.now().hour
    part = "morning" if 5 <= hour < 12 else "afternoon" if 12 <= hour < 17 else "evening"
    speech.speak(f"Good {part}{' ' + name if name else ''}. I am Ultron. How can I help you?")


def check_reminders(data):
    now = time.time()
    due = [r for r in data["reminders"] if r["due"] <= now]
    if due:
        data["reminders"] = [r for r in data["reminders"] if r["due"] > now]
        storage.save_data(data)
        for reminder in due:
            speech.speak(f"Reminder: {reminder['task']}")


def handle(query, data):
    """Act on one command. Return False when the user wants to quit."""
    query = query.strip().rstrip(".?!")
    if not query:
        return True

    if re.fullmatch(r"(exit|quit|stop|bye|goodbye)", query):
        speech.speak("Goodbye!")
        return False

    # Commands that carry free text are checked first.
    if m := re.match(r"(?:write|take|make) a note(?: that)?\s*(.*)", query):
        note = m[1] or speech.ask("What should I write?")
        if note:
            with storage.NOTES_FILE.open("a", encoding="utf-8") as file:
                file.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M}  {note}\n")
            speech.speak("Note saved.")
    elif query == "read my notes":
        text = storage.NOTES_FILE.read_text(encoding="utf-8") if storage.NOTES_FILE.exists() else ""
        speech.speak(text or "You have no notes.")
    elif m := re.match(r"remind me to (.+) in (\d+|a|an|one) (second|minute|hour)s?$", query):
        amount = int(m[2]) if m[2].isdigit() else 1
        seconds = amount * {"second": 1, "minute": 60, "hour": 3600}[m[3]]
        data["reminders"].append({"task": m[1], "due": time.time() + seconds})
        storage.save_data(data)
        speech.speak(f"I'll remind you to {m[1]} in {amount} {m[3]}{'s' if amount != 1 else ''}.")
    elif query.startswith("remind me"):
        speech.speak("Please say: remind me to call mom in 5 minutes.")
    elif m := re.match(r"add (.+) to (?:my )?(?:to[- ]?do)(?: list)?$", query):
        data["todos"].append(m[1])
        storage.save_data(data)
        speech.speak(f"Added {m[1]} to your list.")
    elif m := re.match(r"remove (.+) from (?:my )?(?:to[- ]?do)(?: list)?$", query):
        if m[1] in data["todos"]:
            data["todos"].remove(m[1])
            storage.save_data(data)
            speech.speak(f"Removed {m[1]}.")
        else:
            speech.speak("That isn't on your list.")
    elif re.search(r"\b(read|show|what's on) my to[- ]?do", query):
        speech.speak("Your list: " + ", ".join(data["todos"]) if data["todos"] else "Your list is empty.")
    elif m := re.match(r"call me (.+)", query):
        data["name"] = m[1].title()
        storage.save_data(data)
        speech.speak(f"Okay, I'll call you {data['name']}.")
    elif query == "add a command":
        phrase = speech.ask("What phrase should I listen for?")
        site = speech.ask("Which website should it open? For example, stackoverflow dot com.")
        site = site.replace(" dot ", ".").replace(" ", "")
        if phrase and "." in site:
            data["custom"][phrase] = site if site.startswith("http") else f"https://{site}"
            storage.save_data(data)
            speech.speak(f"Saved. Say {phrase} to open it.")
        else:
            speech.speak("I couldn't save that command.")
    elif query in data["custom"]:
        speech.speak(f"Running {query}.")
        actions.open_url(data["custom"][query])
    elif m := re.match(r"open (\w+)$", query):
        if m[1] in SITES:
            speech.speak(f"Opening {m[1]}.")
            actions.open_url(SITES[m[1]])
        else:
            speech.speak("I don't know that website. Say add a command to teach me.")
    elif m := (re.match(r"(?:search )?wikipedia (?:for )?(.+)", query)
               or re.match(r"search (.+) on wikipedia$", query)
               or re.match(r"(?:who is|who was|tell me about) (.+)", query)):
        actions.wikipedia_summary(m[1])
    elif m := re.match(r"(?:search|google)(?: for)? (.+)", query):
        speech.speak(f"Searching for {m[1]}.")
        actions.open_url("https://www.google.com/search?q=" + urllib.parse.quote_plus(m[1]))
    elif re.fullmatch(r"(what('s| is) the )?time( now)?|what time is it", query):
        speech.speak(f"It is {datetime.datetime.now():%I:%M %p}.")
    elif re.fullmatch(r"(what('s| is) (the |today's ))?date( today)?", query):
        speech.speak(f"Today is {datetime.datetime.now():%A, %d %B %Y}.")
    elif re.fullmatch(r"(shut ?down|restart|lock)(?: the| my)?(?: computer| system| pc)?", query):
        word = query.split()[0]
        actions.power_action("shutdown" if word.startswith("shut") else word)
    elif re.search(r"\btake (a )?(photo|picture)\b", query):
        actions.take_photo()
    elif re.fullmatch(r"(hello|hi|hey)( ultron)?", query):
        speech.speak(random.choice(["Hello!", "Hi there!", "Hey, good to hear you."]))
    elif "how are you" in query:
        speech.speak("I'm doing well, thank you. How can I help?")
    elif "your name" in query:
        speech.speak("I'm Ultron, your voice assistant.")
    elif query in ("thanks", "thank you"):
        speech.speak("You're welcome.")
    elif query == "help":
        speech.speak("Try: open Google, search Wikipedia for India, what is the time, "
              "take a note, add milk to my to do list, or exit.")
    elif ai.api_key():
        speech.speak(ai.answer(query))
    else:
        speech.speak("I don't know that command yet. Say help to hear examples.")
    return True
