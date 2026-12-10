"""
description: Unit tests for the Quick Wrapped story renderer and card models, with an injected template and no filesystem.
last_updated: 2026-12-09
"""

import json
import unittest

from pydantic import ValidationError
from quick_wrapped_models import Story
from quick_wrapped_story import StoryRenderer

TEMPLATE = '<script type="application/json" id="d">__STORY__</script>'


def story(**overrides: object) -> Story:
    fields: dict[str, object] = {
        "year": 2026,
        "cards": [{"theme": "dark", "label": "Chats", "big": 189}],
        "recap_cards": [],
    }
    fields.update(overrides)
    return Story.model_validate(fields)


def embedded(page: str) -> dict[str, object]:
    return json.loads(
        page.removeprefix(TEMPLATE.split("__STORY__")[0]).removesuffix("</script>")
    )


class TestStoryRenderer(unittest.TestCase):
    def test_render_embeds_the_cards_as_json(self) -> None:
        page = StoryRenderer(TEMPLATE, story()).render()
        self.assertEqual(embedded(page)["cards"][0]["big"], "189")

    def test_render_keeps_markup_in_text_from_closing_the_script(self) -> None:
        name = "</script><script>alert(1)</script> & <b>"
        cards = [{"theme": "light", "label": "Top person", "big": name}]
        page = StoryRenderer(TEMPLATE, story(cards=cards)).render()
        self.assertEqual(page.count("</script>"), 1)
        self.assertEqual(embedded(page)["cards"][0]["big"], name)

    def test_render_rejects_a_template_without_one_placeholder(self) -> None:
        with self.assertRaises(ValueError):
            StoryRenderer("<html></html>", story()).render()

    def test_story_rejects_a_recap_section_without_content(self) -> None:
        recap = [{"title": "Your year", "sections": [{"label": "Chats"}]}]
        with self.assertRaises(ValidationError):
            story(recap_cards=recap)

    def test_story_rejects_an_unknown_card_field(self) -> None:
        with self.assertRaises(ValidationError):
            story(cards=[{"theme": "dark", "label": "Chats", "bigg": "1"}])

    def test_story_rejects_more_than_two_recap_cards(self) -> None:
        recap = [{"title": "x", "sections": [{"label": "a", "big": "1"}]}] * 3
        with self.assertRaises(ValidationError):
            story(recap_cards=recap)


if __name__ == "__main__":
    unittest.main()
