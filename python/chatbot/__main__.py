"""Entry point: python -m chatbot [--text]"""
import logging

from . import commands, speech, storage


def main():
    logging.basicConfig(filename=storage.ROOT / "chatbot.log", level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    data = storage.load_data()
    commands.wishMe(data["name"])
    try:
        while True:
            commands.check_reminders(data)  # in text mode, runs after you press Enter
            if not commands.handle(speech.takeCommand(), data):
                break
    except (KeyboardInterrupt, EOFError):
        speech.speak("Goodbye!")
    except (OSError, AttributeError, ImportError) as error:
        print(f"Microphone or setup problem: {error}\nSee README.md, or run with --text.")


if __name__ == "__main__":
    main()
