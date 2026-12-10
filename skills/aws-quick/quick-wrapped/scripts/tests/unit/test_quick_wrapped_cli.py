"""
description: Unit tests for the Quick Wrapped CLI's argument handling and bad-input responses, with no filesystem.
last_updated: 2026-12-09
"""

import contextlib
import io
import json
import unittest

import quick_wrapped_cli


def run(argv: list[str]) -> tuple[int, str]:
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        code = quick_wrapped_cli.main(argv)
    return code, out.getvalue()


class TestQuickWrappedCli(unittest.TestCase):
    def test_main_returns_stats_as_json(self) -> None:
        request = json.dumps(
            {"year": 2026, "time_zone": "UTC", "message_times": [1767268800]}
        )
        code, out = run(["stats", "--request-json", request])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["stats"]["messages"], 1)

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
