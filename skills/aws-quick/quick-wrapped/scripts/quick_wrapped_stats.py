"""
description: Computes the Quick Wrapped chat stats from the raw query rows (chats, days with a new chat, busiest month and day, prime time, after-midnight messages, title words, and a repeat project), converting each time to local time with the rules that applied on its date, so every run gets the same numbers.
last_updated: 2026-12-09
"""

from __future__ import annotations

import datetime as dt
from collections import Counter
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from quick_wrapped_models import (
    DayCount,
    MonthCount,
    RepeatProject,
    StatsRequest,
    StatsResult,
    WordCount,
)

AFTER_MIDNIGHT_END_HOUR = 5
MIN_TITLE_WORD_LENGTH = 4
TOP_TITLE_WORDS = 12
NOON = 12
TITLE_PUNCTUATION = ".,:;!?()[]\"'"
STOP_WORDS = frozenset(
    "a an the is are was were be to of in for on with at by from as and or if it its "
    "this that my me i you your can please new chat conversation untitled".split()
)


class LocalClock:
    """Converts unix timestamps to local time for one time zone (pure)."""

    def __init__(self, request: StatsRequest) -> None:
        self.request = request

    def convert(self) -> tuple[list[tuple[str, dt.datetime]], list[dt.datetime], bool]:
        """Return local (title, created) chats, local message times, and whether times are approximate."""
        zone, approximate = self._zone()
        sessions = [
            (session.title, self._local(session.created_at, zone))
            for session in self.request.sessions
        ]
        messages = [self._local(stamp, zone) for stamp in self.request.message_times]
        return sessions, messages, approximate

    def _zone(self) -> tuple[dt.tzinfo, bool]:
        if self.request.time_zone:
            try:
                return ZoneInfo(self.request.time_zone), False
            except (ZoneInfoNotFoundError, ValueError):
                if self.request.utc_offset_hours is None:
                    raise ValueError(
                        f"unknown time zone {self.request.time_zone!r}; pass utc_offset_hours"
                    ) from None
        offset = dt.timedelta(hours=self.request.utc_offset_hours or 0)
        return dt.timezone(offset), True

    @staticmethod
    def _local(stamp: float, zone: dt.tzinfo) -> dt.datetime:
        return dt.datetime.fromtimestamp(stamp, tz=dt.UTC).astimezone(zone)


class ChatStatsCalculator:
    """Computes every Quick Wrapped chat stat from local times (pure)."""

    def __init__(self, request: StatsRequest) -> None:
        self.request = request

    def compute(self) -> StatsResult:
        """Return the stats for the requested year."""
        sessions, messages, approximate = LocalClock(self.request).convert()
        year = self.request.year
        chats = [
            (title, created) for title, created in sessions if created.year == year
        ]
        own = [stamp for stamp in messages if stamp.year == year]
        result = StatsResult(
            year=year,
            times_approximate=approximate,
            chats=len(chats),
            messages=len(own),
        )
        if chats:
            self._add_chat_stats(result, chats)
        if own:
            self._add_hour_stats(result, own)
        return result

    def _add_chat_stats(
        self, result: StatsResult, chats: list[tuple[str, dt.datetime]]
    ) -> None:
        dates = [created.date() for _, created in chats]
        result.first_chat = min(dates).isoformat()
        result.days_with_new_chat = len(set(dates))
        months = Counter(created.month for _, created in chats)
        month, month_chats = min(months.items(), key=lambda kv: (-kv[1], kv[0]))
        result.busiest_month = MonthCount(month=month, chats=month_chats)
        days = Counter(dates)
        day, day_chats = min(days.items(), key=lambda kv: (-kv[1], kv[0]))
        result.busiest_day = DayCount(date=day.isoformat(), chats=day_chats)
        result.title_words = self._title_words([title for title, _ in chats])
        result.project = self._project(chats)

    @staticmethod
    def _title_words(titles: list[str]) -> list[WordCount]:
        words: Counter[str] = Counter()
        for title in titles:
            words.update(
                {
                    word
                    for word in (
                        raw.strip(TITLE_PUNCTUATION).lower() for raw in title.split()
                    )
                    if len(word) >= MIN_TITLE_WORD_LENGTH and word not in STOP_WORDS
                }
            )
        ranked = sorted(words.items(), key=lambda kv: (-kv[1], kv[0]))[:TOP_TITLE_WORDS]
        return [WordCount(word=word, chats=count) for word, count in ranked]

    def _project(self, chats: list[tuple[str, dt.datetime]]) -> RepeatProject | None:
        topic = [word.lower() for word in self.request.topic_words if word.strip()]
        if not topic:
            return None
        hits = [
            created.date()
            for title, created in chats
            if any(word in title.lower() for word in topic)
        ]
        if not hits:
            return None
        first, last = min(hits), max(hits)
        return RepeatProject(
            words=topic,
            chats=len(hits),
            days=len(set(hits)),
            first=first.isoformat(),
            last=last.isoformat(),
            span_days=(last - first).days,
        )

    @staticmethod
    def _add_hour_stats(result: StatsResult, own: list[dt.datetime]) -> None:
        hours = Counter(stamp.hour for stamp in own)
        prime, _ = min(hours.items(), key=lambda kv: (-kv[1], kv[0]))
        result.prime_hour = prime
        suffix = "AM" if prime < NOON else "PM"
        result.prime_time = f"{prime % NOON or NOON} {suffix}"
        late = [stamp for stamp in own if stamp.hour < AFTER_MIDNIGHT_END_HOUR]
        result.after_midnight = len(late)
        result.after_midnight_nights = len({stamp.date() for stamp in late})
