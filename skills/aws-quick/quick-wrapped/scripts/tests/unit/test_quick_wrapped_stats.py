"""
description: Unit tests for the Quick Wrapped chat stats, with injected rows and no filesystem.
last_updated: 2026-12-09
"""

import datetime as dt
import unittest
from zoneinfo import ZoneInfo

from quick_wrapped_models import ChatSession, StatsRequest
from quick_wrapped_stats import ChatStatsCalculator

LA = "America/Los_Angeles"


def stamp(year: int, month: int, day: int, hour: int, zone: str = LA) -> float:
    """Unix time for a local wall-clock time."""
    return dt.datetime(year, month, day, hour, tzinfo=ZoneInfo(zone)).timestamp()


def request(**overrides: object) -> StatsRequest:
    fields: dict[str, object] = {"year": 2026, "time_zone": LA}
    fields.update(overrides)
    return StatsRequest.model_validate(fields)


class TestChatStatsCalculator(unittest.TestCase):
    def test_compute_counts_chats_and_days_with_a_new_chat(self) -> None:
        sessions = [
            ChatSession(title="Budget plan", created_at=stamp(2026, 3, 2, 9)),
            ChatSession(title="Budget review", created_at=stamp(2026, 3, 2, 15)),
            ChatSession(title="Launch notes", created_at=stamp(2026, 7, 28, 10)),
        ]
        result = ChatStatsCalculator(request(sessions=sessions)).compute()
        self.assertEqual((result.chats, result.days_with_new_chat), (3, 2))
        self.assertEqual(result.first_chat, "2026-03-02")
        self.assertEqual(
            (result.busiest_month.month, result.busiest_month.chats), (3, 2)
        )

    def test_compute_uses_daylight_saving_on_each_date(self) -> None:
        winter = stamp(2026, 1, 10, 15)
        summer = stamp(2026, 7, 10, 15)
        result = ChatStatsCalculator(request(message_times=[winter, summer])).compute()
        self.assertEqual(result.prime_time, "3 PM")
        self.assertFalse(result.times_approximate)

    def test_compute_counts_after_midnight_messages_and_nights(self) -> None:
        times = [
            stamp(2026, 5, 1, 0),
            stamp(2026, 5, 1, 4),
            stamp(2026, 5, 2, 1),
            stamp(2026, 5, 2, 5),
        ]
        result = ChatStatsCalculator(request(message_times=times)).compute()
        self.assertEqual((result.after_midnight, result.after_midnight_nights), (3, 2))

    def test_compute_leaves_out_rows_from_other_years(self) -> None:
        sessions = [ChatSession(title="Old", created_at=stamp(2025, 12, 31, 23))]
        result = ChatStatsCalculator(request(sessions=sessions)).compute()
        self.assertEqual(result.chats, 0)
        self.assertIsNone(result.first_chat)

    def test_compute_finds_the_repeat_project_from_topic_words(self) -> None:
        sessions = [
            ChatSession(title="Atlas kickoff", created_at=stamp(2026, 2, 1, 9)),
            ChatSession(title="atlas status", created_at=stamp(2026, 2, 11, 9)),
            ChatSession(title="Lunch ideas", created_at=stamp(2026, 2, 12, 9)),
        ]
        result = ChatStatsCalculator(
            request(sessions=sessions, topic_words=["Atlas"])
        ).compute()
        self.assertEqual((result.project.chats, result.project.span_days), (2, 10))
        self.assertEqual(result.title_words[0].word, "atlas")

    def test_compute_marks_times_approximate_with_a_fixed_offset(self) -> None:
        result = ChatStatsCalculator(
            request(
                time_zone=None,
                utc_offset_hours=0,
                message_times=[stamp(2026, 6, 1, 12, "UTC")],
            )
        ).compute()
        self.assertTrue(result.times_approximate)
        self.assertEqual(result.prime_time, "12 PM")

    def test_compute_rejects_an_unknown_zone_without_an_offset(self) -> None:
        with self.assertRaises(ValueError):
            ChatStatsCalculator(request(time_zone="Not/AZone")).compute()

    def test_request_rejects_missing_clock(self) -> None:
        with self.assertRaises(ValueError):
            StatsRequest.model_validate({"year": 2026})


if __name__ == "__main__":
    unittest.main()
