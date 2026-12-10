"""
description: The Quick Wrapped entry point. An argparse CLI with three commands: stats (count the chat stats from query rows), build (write the story page to a file), and render (print the story page for an inline view). Each prints one JSON response with exit_code and summary, except render, which prints the page.
last_updated: 2026-12-09

Usage:
    python quick_wrapped_cli.py stats --request-json '<StatsRequest JSON>'
    python quick_wrapped_cli.py build --story-json '<Story JSON>' --out <path.html>
    python quick_wrapped_cli.py render --story-json '<Story JSON>'
In AWS Quick, import the module and call main([...]) with the same arguments.
Exit codes: 0 done, 2 bad input.
"""

from __future__ import annotations

import argparse
import sys
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ValidationError
from quick_wrapped_models import StatsRequest, Story
from quick_wrapped_stats import ChatStatsCalculator
from quick_wrapped_story import StoryRenderer

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "story.html"
EXIT_OK = 0
EXIT_BAD_INPUT = 2
HTML_SUFFIX = ".html"


class Command(StrEnum):
    STATS = "stats"
    BUILD = "build"
    RENDER = "render"


COMMAND_HELP = {
    Command.STATS: "Count the chat stats from the sessions and message-time query rows.",
    Command.BUILD: "Write the story page to an .html file.",
    Command.RENDER: "Print the story page, for a platform that shows HTML inline.",
}


class CliResponse(BaseModel):
    exit_code: int
    summary: str
    out: str | None = None
    stats: dict[str, object] | None = None


class StoryFileWriter:
    """Reads the template, renders the story, and writes the page (I/O)."""

    def __init__(self, story: Story, out: Path) -> None:
        self.story = story
        self.out = out

    def write(self) -> Path:
        """Write the page and return its path."""
        if self.out.suffix.lower() != HTML_SUFFIX:
            raise ValueError(f"--out must end in {HTML_SUFFIX}")
        page = StoryRenderer(TEMPLATE.read_text(encoding="utf-8"), self.story).render()
        self.out.parent.mkdir(parents=True, exist_ok=True)
        self.out.write_text(page, encoding="utf-8", newline="\n")
        return self.out


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="quick_wrapped_cli", description="Quick Wrapped stats and story builder."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    stats = commands.add_parser(Command.STATS, help=COMMAND_HELP[Command.STATS])
    stats.add_argument(
        "--request-json",
        required=True,
        help="StatsRequest JSON: year, time_zone (or utc_offset_hours), sessions "
        "[{title, created_at}], message_times [unix seconds], topic_words.",
    )
    for command in (Command.BUILD, Command.RENDER):
        sub = commands.add_parser(command, help=COMMAND_HELP[command])
        sub.add_argument(
            "--story-json",
            required=True,
            help="Story JSON: year, cards, recap_cards, as references/cards.md describes.",
        )
        if command is Command.BUILD:
            sub.add_argument(
                "--out", required=True, help="Path of the .html file to write."
            )
    return parser


def _emit(response: CliResponse) -> int:
    sys.stdout.write(response.model_dump_json(exclude_none=True) + "\n")
    return response.exit_code


def _run(args: argparse.Namespace) -> int:
    match Command(args.command):
        case Command.STATS:
            request = StatsRequest.model_validate_json(args.request_json)
            result = ChatStatsCalculator(request).compute()
            return _emit(
                CliResponse(
                    exit_code=EXIT_OK,
                    summary=f"{result.chats} chats and {result.messages} messages in {result.year}",
                    stats=result.model_dump(),
                )
            )
        case Command.BUILD:
            story = Story.model_validate_json(args.story_json)
            out = StoryFileWriter(story, Path(args.out)).write()
            return _emit(
                CliResponse(
                    exit_code=EXIT_OK,
                    summary=f"wrote {len(story.cards)} cards and {len(story.recap_cards)} recap cards",
                    out=str(out),
                )
            )
        case Command.RENDER:
            story = Story.model_validate_json(args.story_json)
            sys.stdout.write(
                StoryRenderer(TEMPLATE.read_text(encoding="utf-8"), story).render()
            )
            return EXIT_OK


def main(argv: list[str] | None = None) -> int:
    """Run one command and return its exit code. Never raises SystemExit."""
    try:
        args = _parser().parse_args(argv)
    except SystemExit as stop:
        return stop.code if isinstance(stop.code, int) else EXIT_BAD_INPUT
    try:
        return _run(args)
    except (ValidationError, ValueError) as error:
        return _emit(CliResponse(exit_code=EXIT_BAD_INPUT, summary=str(error)))


if __name__ == "__main__":
    sys.exit(main())
