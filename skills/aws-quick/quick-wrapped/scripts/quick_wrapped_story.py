"""
description: Renders the Quick Wrapped story page by placing the validated cards, as JSON that is safe inside a script element, into the single placeholder in assets/story.html. Layout and motion live in the template, so only the card text changes between runs.
last_updated: 2026-12-09
"""

from __future__ import annotations

from quick_wrapped_models import Story

PLACEHOLDER = "__STORY__"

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


class StoryRenderer:
    """Builds the story page from the template text and a story (pure)."""

    def __init__(self, template: str, story: Story) -> None:
        self.template = template
        self.story = story

    def render(self) -> str:
        """Return the finished HTML page."""
        if self.template.count(PLACEHOLDER) != 1:
            raise ValueError(f"the story template needs exactly one {PLACEHOLDER}")
        data = self.story.model_dump_json().translate(SCRIPT_SAFE)
        return self.template.replace(PLACEHOLDER, data)
