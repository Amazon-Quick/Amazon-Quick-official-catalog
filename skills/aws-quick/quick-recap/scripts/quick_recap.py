"""
description: The Quick recap script, in one file so it loads in the AWS Quick sandbox with no import path. It counts the chat stats from query rows, validates the story, and builds the story page from assets/story.html. Commands: stats, build, render. Each prints one JSON line with exit_code and summary, except render, which prints the page.
last_updated: 2026-12-10

In AWS Quick, run it with run_python using this file as its file argument, then call
main(["stats", "--request-json", ...]), main(["build", "--story-json", ..., "--out", ...], skill_dir=SKILL_DIR)
or main(["render", "--story-json", ...], skill_dir=SKILL_DIR).
Exit codes: 0 done, 2 bad input.
"""

import argparse
import datetime as dt
import os
from collections import Counter
from enum import StrEnum
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    field_validator,
    model_validator,
)

MAX_CARDS = 12
MAX_RECAP_CARDS = 2
BAND_COLUMNS = 6
STORY_ROWS = 4
RECAP_ROWS = 3
BLOCK_FIELDS = 6
AFTER_MIDNIGHT_END_HOUR = 5
MIN_TITLE_WORD_LENGTH = 4
TOP_TITLE_WORDS = 12
NOON = 12
WORDS_PER_PAGE = 250
TITLE_PUNCTUATION = ".,:;!?()[]\"'"
STOP_WORDS = frozenset(
    "a an the is are was were be to of in for on with at by from as and or if it its "
    "this that my me i you your can please new chat conversation untitled".split()
)
PLACEHOLDER = "__STORY__"
TEMPLATE_PATH = os.path.join("assets", "story.html")
EXIT_OK = 0
EXIT_BAD_INPUT = 2
HTML_SUFFIX = ".html"

# Characters that could end the JSON script element or break the JavaScript
# parser, mapped to JSON escapes that decode to the same text.
SCRIPT_SAFE = str.maketrans(
    {
        "<": "\\u003c",
        ">": "\\u003e",
        "&": "\\u0026",
        "\u2028": "\\u2028",
        "\u2029": "\\u2029",
    }
)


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
    def _none_title_is_empty(cls, value):
        return value or ""


class MessageWords(StrictModel):
    timestamp: float
    words: int = Field(ge=0)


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
    message_words: list[MessageWords] = Field(default_factory=list)
    topic_words: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _needs_a_clock(self):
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
    words: int = 0
    pages: int = 0
    longest_message_words: int = 0


class StoryStat(StrictModel):
    value: str
    label: str

    @field_validator("value", mode="before")
    @classmethod
    def _value_as_text(cls, value):
        return str(value)


class StoryCard(StrictModel):
    theme: Theme
    label: str = Field(min_length=1)
    big: str | None = None
    name: bool = Field(default=False, description="True for a name, such as a person.")
    title: bool = Field(
        default=False,
        description="True for a sentence-length big value, such as the intro title.",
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
    def _big_as_text(cls, value):
        return None if value is None else str(value)


class RecapSection(StrictModel):
    label: str = Field(min_length=1)
    big: str | None = None
    lines: list[str] = Field(default_factory=list)
    small: bool = False
    wide: bool = False

    @field_validator("big", mode="before")
    @classmethod
    def _big_as_text(cls, value):
        return None if value is None else str(value)

    @model_validator(mode="after")
    def _needs_content(self):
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


class Look(StrictModel):
    """The block look, recreated from the example image at build time. The skill ships none of it."""

    colors: list[str] = Field(min_length=1, max_length=12)
    glyphs: dict[str, list[str]] = Field(min_length=1)
    layouts: list[list[list[int | str]]] = Field(min_length=1, max_length=6)
    end_layouts: list[list[list[int | str]]] = Field(
        min_length=1, max_length=MAX_RECAP_CARDS
    )

    @field_validator("colors")
    @classmethod
    def _hex_colors(cls, value):
        for color in value:
            if len(color) != 7 or not color.startswith("#"):
                raise ValueError(f"colors must be #RRGGBB, got {color!r}")
        return value

    @model_validator(mode="after")
    def _bands_fit(self):
        self._check_bands(self.layouts, STORY_ROWS, "layouts")
        self._check_bands(self.end_layouts, RECAP_ROWS, "end_layouts")
        return self

    def _check_bands(self, bands, rows, name):
        for index, band in enumerate(bands):
            taken = set()
            for block in band:
                where = f"{name}[{index}] block {block}"
                if len(block) != BLOCK_FIELDS:
                    raise ValueError(f"{where} needs {BLOCK_FIELDS} values")
                col, row, width, height, color, glyph = block
                if not all(isinstance(n, int) for n in block[:5]) or not isinstance(
                    glyph, str
                ):
                    raise ValueError(f"{where} needs 5 whole numbers and a glyph name")
                if (
                    min(col, row) < 0
                    or min(width, height) < 1
                    or col + width > BAND_COLUMNS
                    or row + height > rows
                ):
                    raise ValueError(
                        f"{where} does not fit {BAND_COLUMNS} columns by {rows} rows"
                    )
                if not 0 <= color < len(self.colors):
                    raise ValueError(f"{where} uses a color index with no color")
                if glyph not in self.glyphs:
                    raise ValueError(f"{where} uses a glyph that is not defined")
                cells = {
                    (c, r)
                    for c in range(col, col + width)
                    for r in range(row, row + height)
                }
                if cells & taken:
                    raise ValueError(f"{where} overlaps another block")
                taken |= cells


class Story(StrictModel):
    year: int = Field(ge=2000, le=2100)
    cards: list[StoryCard] = Field(min_length=1, max_length=MAX_CARDS)
    recap_cards: list[RecapCard] = Field(
        default_factory=list, max_length=MAX_RECAP_CARDS
    )
    look: Look | None = None


class CliResponse(BaseModel):
    exit_code: int
    summary: str
    out: str | None = None
    stats: dict | None = None


class LocalClock:
    """Converts unix timestamps to local time for one time zone (pure)."""

    def __init__(self, request):
        self.request = request

    def zone(self):
        """Return the time zone and whether times are approximate."""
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
    def local(stamp, zone):
        return dt.datetime.fromtimestamp(stamp, tz=dt.UTC).astimezone(zone)


class ChatStatsCalculator:
    """Computes every Quick recap chat stat from local times (pure)."""

    def __init__(self, request):
        self.request = request

    def compute(self):
        """Return the stats for the requested year."""
        clock = LocalClock(self.request)
        zone, approximate = clock.zone()
        year = self.request.year
        chats = [
            (s.title, clock.local(s.created_at, zone)) for s in self.request.sessions
        ]
        chats = [(t, c) for t, c in chats if c.year == year]
        own = [clock.local(s, zone) for s in self.request.message_times]
        own = [s for s in own if s.year == year]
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
        self._add_word_stats(result, clock, zone)
        return result

    def _add_chat_stats(self, result, chats):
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
    def _title_words(titles):
        words = Counter()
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

    def _project(self, chats):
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
    def _add_hour_stats(result, own):
        hours = Counter(stamp.hour for stamp in own)
        prime, _ = min(hours.items(), key=lambda kv: (-kv[1], kv[0]))
        result.prime_hour = prime
        suffix = "AM" if prime < NOON else "PM"
        result.prime_time = f"{prime % NOON or NOON} {suffix}"
        late = [stamp for stamp in own if stamp.hour < AFTER_MIDNIGHT_END_HOUR]
        result.after_midnight = len(late)
        result.after_midnight_nights = len({stamp.date() for stamp in late})

    def _add_word_stats(self, result, clock, zone):
        counts = [
            row.words
            for row in self.request.message_words
            if clock.local(row.timestamp, zone).year == result.year
        ]
        result.words = sum(counts)
        result.pages = round(result.words / WORDS_PER_PAGE)
        result.longest_message_words = max(counts, default=0)


# The AWS Quick sandbox runs a script with type hints kept as text and no importable
# module, so each model is rebuilt here, once every model exists, to resolve its hints.
for _model in [
    value
    for value in list(globals().values())
    if isinstance(value, type)
    and issubclass(value, BaseModel)
    and value is not BaseModel
]:
    _model.model_rebuild(force=True, _types_namespace=globals())


class StoryRenderer:
    """Builds the story page from the template text and a story (pure)."""

    def __init__(self, template, story):
        self.template = template
        self.story = story

    def render(self):
        """Return the finished HTML page."""
        if self.template.count(PLACEHOLDER) != 1:
            raise ValueError(f"the story template needs exactly one {PLACEHOLDER}")
        data = self.story.model_dump_json().translate(SCRIPT_SAFE)
        return self.template.replace(PLACEHOLDER, data)


def read_template(skill_dir):
    """Read assets/story.html from the skill folder (I/O)."""
    if not skill_dir:
        raise ValueError("pass skill_dir, the skill's base directory")
    with open(os.path.join(skill_dir, TEMPLATE_PATH), encoding="utf-8") as handle:
        return handle.read()


def write_story(story, out, skill_dir):
    """Render the story and write the page (I/O). Returns the path."""
    if not out.lower().endswith(HTML_SUFFIX):
        raise ValueError(f"--out must end in {HTML_SUFFIX}")
    page = StoryRenderer(read_template(skill_dir), story).render()
    folder = os.path.dirname(out)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(page)
    return out


def _parser():
    parser = argparse.ArgumentParser(
        prog="quick_recap", description="Quick recap stats and story builder."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    stats = commands.add_parser(
        "stats", help="Count the chat stats from the query rows."
    )
    stats.add_argument(
        "--request-json",
        required=True,
        help="StatsRequest JSON: year, time_zone (or utc_offset_hours), sessions, "
        "message_times, message_words, topic_words.",
    )
    for command, text in (
        ("build", "Write the story page to an .html file."),
        ("render", "Print the story page, for a platform that shows HTML inline."),
    ):
        sub = commands.add_parser(command, help=text)
        sub.add_argument(
            "--story-json", required=True, help="Story JSON: year, cards, recap_cards."
        )
        if command == "build":
            sub.add_argument(
                "--out", required=True, help="Path of the .html file to write."
            )
    return parser


def _emit(response):
    print(response.model_dump_json(exclude_none=True))
    return response.exit_code


def _run(args, skill_dir):
    if args.command == "stats":
        request = StatsRequest.model_validate_json(args.request_json)
        result = ChatStatsCalculator(request).compute()
        return _emit(
            CliResponse(
                exit_code=EXIT_OK,
                summary=f"{result.chats} chats and {result.messages} messages in {result.year}",
                stats=result.model_dump(),
            )
        )
    story = Story.model_validate_json(args.story_json)
    if args.command == "build":
        out = write_story(story, args.out, skill_dir)
        return _emit(
            CliResponse(
                exit_code=EXIT_OK,
                summary=f"wrote {len(story.cards)} cards and {len(story.recap_cards)} recap cards",
                out=out,
            )
        )
    print(StoryRenderer(read_template(skill_dir), story).render())
    return EXIT_OK


def main(argv=None, skill_dir=None):
    """Run one command and return its exit code. Never raises SystemExit."""
    try:
        args = _parser().parse_args(argv)
    except SystemExit as stop:
        return stop.code if isinstance(stop.code, int) else EXIT_BAD_INPUT
    try:
        return _run(args, skill_dir)
    except (ValidationError, ValueError, OSError) as error:
        return _emit(CliResponse(exit_code=EXIT_BAD_INPUT, summary=str(error)))


if __name__ == "__main__":
    import sys

    _script = os.path.abspath(sys.argv[0])
    raise SystemExit(
        main(sys.argv[1:], skill_dir=os.path.dirname(os.path.dirname(_script)))
    )
