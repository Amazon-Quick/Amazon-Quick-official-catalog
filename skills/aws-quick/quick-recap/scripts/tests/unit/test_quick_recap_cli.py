"""
description: Unit tests for the Quick recap CLI's argument handling, file output and bad-input responses. They load the script the way AWS Quick does.
last_updated: 2026-12-10
"""

import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[3]


def load() -> dict[str, object]:
    """Load the script as one module from its file path, with no import path."""
    path = SKILL_DIR / "scripts" / "quick_recap.py"
    spec = importlib.util.spec_from_file_location("quick_recap", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules["quick_recap"] = module
    spec.loader.exec_module(module)
    return vars(module)


QR = load()

main = QR["main"]


def run(argv: list[str], **kwargs: object) -> tuple[int, str]:
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        code = main(argv, **kwargs)
    return code, out.getvalue()


class TestQuickRecapCli(unittest.TestCase):
    def test_main_returns_stats_as_json(self) -> None:
        request = json.dumps(
            {"year": 2026, "time_zone": "UTC", "message_times": [1767268800]}
        )
        code, out = run(["stats", "--request-json", request])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["stats"]["messages"], 1)

    def test_main_builds_the_page_from_the_skill_folder(self) -> None:
        story = json.dumps(
            {"year": 2026, "cards": [{"theme": "dark", "label": "Chats", "big": 1}]}
        )
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "recap.html"
            code, out = run(
                ["build", "--story-json", story, "--out", str(target)],
                skill_dir=str(SKILL_DIR),
            )
            self.assertEqual(code, 0, out)
            self.assertIn("Made with AWS Quick", target.read_text(encoding="utf-8"))

    def test_main_reports_a_missing_skill_dir_without_raising(self) -> None:
        story = json.dumps(
            {"year": 2026, "cards": [{"theme": "dark", "label": "Chats", "big": 1}]}
        )
        code, out = run(["render", "--story-json", story])
        self.assertEqual(code, 2)
        self.assertIn("skill_dir", json.loads(out)["summary"])

    def test_main_reports_bad_story_json_without_raising(self) -> None:
        code, out = run(["render", "--story-json", '{"year": 2026, "cards": []}'])
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(out)["exit_code"], 2)

    def test_main_returns_the_help_exit_code_instead_of_exiting(self) -> None:
        code, _ = run(["--help"])
        self.assertEqual(code, 0)

    def test_main_returns_two_for_an_unknown_command(self) -> None:
        code, _ = run(["shuffle"])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
