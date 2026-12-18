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
    fields: dict[str, object] = {"colors": ["#112233"]}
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

    def test_story_accepts_a_rocket_and_a_clock(self) -> None:
        cards = [
            {"label": "Project", "big": "Launch", "art": "rocket"},
            {"label": "Hours", "big": "3 PM", "art": "clock", "art_hour": 15},
        ]
        page = StoryRenderer(TEMPLATE, story(cards=cards)).render()
        self.assertEqual(embedded(page)["cards"][1]["art_hour"], 15)

    def test_story_rejects_an_unknown_art(self) -> None:
        with self.assertRaises(ValidationError):
            story(cards=[{"label": "Chats", "big": "1", "art": "star"}])

    def test_story_rejects_a_clock_hour_after_23(self) -> None:
        with self.assertRaises(ValidationError):
            story(
                cards=[{"label": "Hours", "big": "1", "art": "clock", "art_hour": 24}]
            )

    def test_story_rejects_unknown_look_fields(self) -> None:
        with self.assertRaises(ValidationError):
            story(look=look(shapes={"dot": ["M0 0h10v10z"]}))

    def test_story_cards_need_no_theme(self) -> None:
        story(cards=[{"label": "Chats", "big": "1"}])

    def test_story_accepts_months_and_a_section(self) -> None:
        card = {"label": "Chats", "big": "9", "section": "Chats", "months": [1] * 12}
        page = StoryRenderer(TEMPLATE, story(cards=[card])).render()
        self.assertEqual(len(embedded(page)["cards"][0]["months"]), 12)

    def test_story_rejects_more_than_twelve_months(self) -> None:
        with self.assertRaises(ValidationError):
            story(cards=[{"label": "Chats", "big": "9", "months": [1] * 13}])

    def test_story_rejects_a_negative_month(self) -> None:
        with self.assertRaises(ValidationError):
            story(cards=[{"label": "Chats", "big": "9", "months": [-1]}])


def template_text() -> str:
    return (SKILL_DIR / "assets" / "story.html").read_text(encoding="utf-8")


def template_script() -> str:
    page = template_text()
    return page[page.rindex("<script>") + len("<script>") : page.rindex("</script>")]


class TestShippedTemplate(unittest.TestCase):
    def test_every_id_the_script_reads_exists_in_the_page(self) -> None:
        page = template_text()
        markup = page[page.index("<body") : page.index("<script")]
        wanted = set(re.findall(r"getElementById\('([\w-]+)'\)", template_script()))
        for name in wanted - {"story-data"}:
            self.assertIn(f'id="{name}"', markup, name)

    def test_script_never_writes_markup_or_runs_text_as_code(self) -> None:
        script = template_script()
        # Built from pieces so a repo-wide search for these terms stays clean.
        banned = [
            "inner" + "HTML",
            "outer" + "HTML",
            "insertAdjacent" + "HTML",
            "document." + "write",
        ]
        for term in banned:
            self.assertNotIn(term, script)
        self.assertIsNone(
            re.search(r"\b" + "ev" + r"al\(|new " + "Func" + "tion", script)
        )

    def test_page_makes_no_network_calls(self) -> None:
        page = template_text().replace("http://www.w3.org/2000/svg", "")
        self.assertIsNone(re.search(r"https?://", page))
        self.assertIsNone(re.search(r"\b(fetch|XMLHttpRequest|WebSocket)\b", page))

    def test_words_are_never_split_mid_word(self) -> None:
        page = template_text()
        for term in ("break-word", "anywhere", "break-all"):
            self.assertNotIn(term, page)

    def test_page_has_no_gradients_or_hard_coded_colors(self) -> None:
        page = template_text()
        self.assertNotIn("gradient(", page)
        self.assertIsNone(re.search(r"#[0-9A-Fa-f]{6}\b", page))

    def test_page_script_brackets_balance(self) -> None:
        script = re.sub(r"'(?:\\.|[^'\\])*'", "''", template_script())
        for opening, closing in ("{}", "()", "[]"):
            self.assertEqual(script.count(opening), script.count(closing), opening)

    def test_page_respects_reduced_motion(self) -> None:
        page = template_text()
        self.assertIn("prefers-reduced-motion:no-preference", page)
        self.assertIn("prefers-reduced-motion", template_script())

    def test_end_screen_can_reach_every_recap_card(self) -> None:
        page = template_text()
        for name in ("eprev", "enext"):
            self.assertIn(f'id="{name}"', page)
        self.assertIn("goRecap", template_script())

    def test_page_has_no_share_or_copy_button(self) -> None:
        page = template_text()
        self.assertNotIn('id="share"', page)
        self.assertNotIn("navigator.share", page)
        self.assertNotIn("navigator.clipboard", page)

    def test_page_names_ember_first_with_no_font_file(self) -> None:
        page = template_text()
        self.assertIn("'Ember Modern Display'", page)
        self.assertNotIn("url(", page)


if __name__ == "__main__":
    unittest.main()
