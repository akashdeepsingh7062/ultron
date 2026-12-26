import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from chatbot import actions, ai, commands, speech, storage


class CommandTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.said = []
        for module, name, value in [(storage, "DATA_FILE", Path(folder.name) / "d.json"),
                            (storage, "NOTES_FILE", Path(folder.name) / "n.txt"),
                            (speech, "speak", self.said.append),
                                    (ai, "api_key", lambda: "")]:
            patcher = patch.object(module, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.data = storage.load_data()

    def run_command(self, text):
        return commands.handle(text, self.data)

    def test_open_google(self):
        with patch("webbrowser.open", return_value=True) as browser:
            self.run_command("open google")
        browser.assert_called_once_with("https://www.google.com")

    def test_todo_and_note(self):
        self.run_command("add buy milk to my to do list")
        self.run_command("take a note exam on monday")
        self.assertEqual(self.data["todos"], ["buy milk"])
        self.assertIn("exam on monday", storage.NOTES_FILE.read_text())

    def test_reminder(self):
        self.run_command("remind me to stretch in 0 seconds")
        commands.check_reminders(self.data)
        self.assertIn("Reminder: stretch", self.said)

    def test_shutdown_needs_confirmation(self):
        with patch.object(speech, "takeCommand", return_value="no"), \
                patch("subprocess.run") as run:
            self.run_command("shut down the computer")
        run.assert_not_called()

    def test_wikipedia_routing(self):
        with patch.object(actions, "wikipedia_summary") as wiki:
            self.run_command("search wikipedia for alan turing")
        wiki.assert_called_once_with("alan turing")

    def test_unknown_and_exit(self):
        self.assertTrue(self.run_command("blah blah"))
        self.assertIn("don't know", self.said[-1])
        self.assertFalse(self.run_command("exit"))


if __name__ == "__main__":
    unittest.main()
