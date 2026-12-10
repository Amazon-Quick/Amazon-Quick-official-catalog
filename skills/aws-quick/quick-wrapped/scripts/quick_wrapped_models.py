"""
description: Pydantic models shared by the Quick Wrapped scripts, for the chat stats request and result and for the story's cards and recap cards.
last_updated: 2026-12-09
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

MAX_CARDS = 12
MAX_RECAP_CARDS = 2


class Theme(StrEnum):
    DARK = "dark"
    LIGHT = "light"


class StrictModel(BaseModel):
    """Rejects unknown fields, so a misspelled key fails instead of being dropped."""

    model_config = ConfigDict(extra="forbid")


class ChatSession(StrictModel):
    title: str = ""
    created_at: float

    @field_validator("title", mode="before")
    @classmethod
    def _none_title_is_empty(cls, value: str | None) -> str:
        return value or ""


class StatsRequest(StrictModel):
    year: int = Field(ge=2000, le=2100)
    time_zone: str | None = Field(
        default=None, description="IANA time zone name, such as America/Los_Angeles."
    )
    utc_offset_hours: float | None = Field(
        default=None,
        ge=-14,
        le=14,
        description="Fixed UTC offset, used only when the time zone is unknown here.",
    )
    sessions: list[ChatSession] = Field(default_factory=list)
    message_times: list[float] = Field(default_factory=list)
    topic_words: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _needs_a_clock(self) -> StatsRequest:
        if self.time_zone is None and self.utc_offset_hours is None:
            raise ValueError("give time_zone or utc_offset_hours")
        return self


class MonthCount(BaseModel):
    month: int
    chats: int


class DayCount(BaseModel):
    date: str
    chats: int


class WordCount(BaseModel):
    word: str
    chats: int


class RepeatProject(BaseModel):
    words: list[str]
    chats: int
    days: int
    first: str
    last: str
    span_days: int


class StatsResult(BaseModel):
    year: int
    times_approximate: bool
    chats: int
    messages: int
    first_chat: str | None = None
    days_with_new_chat: int = 0
    busiest_month: MonthCount | None = None
    busiest_day: DayCount | None = None
    title_words: list[WordCount] = Field(default_factory=list)
    project: RepeatProject | None = None
    prime_hour: int | None = None
    prime_time: str | None = None
    after_midnight: int = 0
    after_midnight_nights: int = 0


class StoryStat(StrictModel):
    value: str
    label: str

    @field_validator("value", mode="before")
    @classmethod
    def _value_as_text(cls, value: str | int | float) -> str:
        return str(value)


class StoryCard(StrictModel):
    theme: Theme
    label: str = Field(min_length=1)
    big: str | None = None
    name: bool = Field(
        default=False, description="True for a long big value, such as a name."
    )
    head: str | None = None
    body: str | None = None
    items: list[str] = Field(
        default_factory=list, description="A numbered list, such as top topics."
    )
    stats: list[StoryStat] = Field(default_factory=list)
    stats_names: list[StoryStat] = Field(
        default_factory=list, description="Shown in place of stats after Include names."
    )

    @field_validator("big", mode="before")
    @classmethod
    def _big_as_text(cls, value: str | int | float | None) -> str | None:
        return None if value is None else str(value)


class RecapSection(StrictModel):
    label: str = Field(min_length=1)
    big: str | None = None
    lines: list[str] = Field(default_factory=list)
    small: bool = False
    wide: bool = False

    @field_validator("big", mode="before")
    @classmethod
    def _big_as_text(cls, value: str | int | float | None) -> str | None:
        return None if value is None else str(value)

    @model_validator(mode="after")
    def _needs_content(self) -> RecapSection:
        if not self.big and not self.lines:
            raise ValueError(f"recap section {self.label!r} needs big or lines")
        return self


class RecapCard(StrictModel):
    title: str = Field(min_length=1)
    theme: Theme = Theme.DARK
    sections: list[RecapSection] = Field(min_length=1)
    sections_names: list[RecapSection] = Field(
        default_factory=list, description="Replaces sections after Include names."
    )


class Story(StrictModel):
    year: int = Field(ge=2000, le=2100)
    cards: list[StoryCard] = Field(min_length=1, max_length=MAX_CARDS)
    recap_cards: list[RecapCard] = Field(
        default_factory=list, max_length=MAX_RECAP_CARDS
    )
