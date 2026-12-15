"""
description: Unit tests for the Quick recap story renderer and card models, with an injected template and no filesystem. They load the script the way AWS Quick does.
last_updated: 2026-12-10
"""

import importlib.util
import json
import re
import sys
import unittest
from pathlib import Path

from pydantic import ValidationError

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

Story = QR["Story"]
StoryRenderer = QR["StoryRenderer"]
TEMPLATE = '<script type="application/json" id="d">__STORY__</script>'


def story(**overrides: object):
    fields: dict[str, object] = {
        "year": 2026,
        "cards": [{"theme": "dark", "label": "Chats", "big": 189}],
        "recap_cards": [],
    }
    fields.update(overrides)
    return Story.model_validate(fields)


def look(**overrides: object) -> dict[str, object]:
    fields: dict[str, object] = {
        "colors": ["#112233"],
        "glyphs": {"dot": ["M0 0h10v10z"]},
        "layouts": [[[0, 0, 2, 2, 0, "dot"]]],
        "end_layouts": [[[0, 0, 3, 3, 0, "dot"]]],
    }
    fields.update(overrides)
    return fields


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

    def test_shipped_template_has_no_logo_font_colors_or_shapes(self) -> None:
        page = (SKILL_DIR / "assets" / "story.html").read_text(encoding="utf-8")
        # Built from pieces so a repo-wide search for these terms stays clean.
        banned = ["<" + "symbol", "@font" + "-face", "base" + "64", "AW" + "SP"]
        for term in banned:
            self.assertNotIn(term, page)
        self.assertIsNone(re.search(r"#[0-9A-Fa-f]{6}", page))
        self.assertIn("Made with AWS Quick", page)

    def test_story_accepts_a_look_and_embeds_it(self) -> None:
        page = StoryRenderer(TEMPLATE, story(look=look())).render()
        self.assertEqual(embedded(page)["look"]["colors"], ["#112233"])

    def test_story_rejects_a_look_with_a_bad_color(self) -> None:
        with self.assertRaises(ValidationError):
            story(look=look(colors=["red"]))

    def test_story_rejects_a_recap_band_taller_than_three_rows(self) -> None:
        with self.assertRaises(ValidationError):
            story(look=look(end_layouts=[[[0, 2, 2, 2, 0, "dot"]]]))

    def test_story_rejects_overlapping_blocks(self) -> None:
        band = [[0, 0, 2, 2, 0, "dot"], [1, 1, 2, 2, 0, "dot"]]
        with self.assertRaises(ValidationError):
            story(look=look(layouts=[band]))

    def test_story_rejects_a_block_with_an_undefined_glyph(self) -> None:
        with self.assertRaises(ValidationError):
            story(look=look(layouts=[[[0, 0, 2, 2, 0, "star"]]]))


if __name__ == "__main__":
    unittest.main()
