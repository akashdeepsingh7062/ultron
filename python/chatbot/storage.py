"""Saved preferences, to-dos, reminders and notes."""
import json
import logging
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "user_data.json"
NOTES_FILE = ROOT / "notes.txt"

logger = logging.getLogger(__name__)

def load_data():
    data = {"name": "", "todos": [], "reminders": [], "custom": {}}
    try:
        data.update(json.loads(DATA_FILE.read_text(encoding="utf-8")))
    except FileNotFoundError:
        pass
    except (OSError, ValueError):
        logger.warning("user_data.json is unreadable; starting fresh")
    return data


def save_data(data):
    DATA_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
