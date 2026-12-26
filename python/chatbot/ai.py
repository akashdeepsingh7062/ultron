"""Answer free-form questions with a model hosted by Groq."""
import json
import logging
import os
import urllib.request
from pathlib import Path

MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-20b")
KEY_FILE = Path(__file__).resolve().parent.parent / "groq_key.txt"
logger = logging.getLogger(__name__)


def api_key():
    key = os.environ.get("GROQ_API_KEY", "")
    if not key and KEY_FILE.exists():
        key = KEY_FILE.read_text(encoding="utf-8-sig")
    return key.strip()


def answer(question):
    """Return a short reply, or an apology if the request fails."""
    body = {"model": MODEL, "max_completion_tokens": 1024, "reasoning_effort": "low", "messages": [
        {"role": "system", "content": "You are Ultron, a helpful personal assistant. "
         "Answer in plain text, in at most three short sentences."},
        {"role": "user", "content": question}]}
    request = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions", data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {api_key()}", "Content-Type": "application/json",
                 "User-Agent": "UltronChatbot/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            reply = json.load(response)["choices"][0]["message"]["content"]
        return reply.strip() or "I don't have an answer for that."
    except Exception:
        logger.exception("Groq request failed")
        return "Sorry, I couldn't reach the AI service."
