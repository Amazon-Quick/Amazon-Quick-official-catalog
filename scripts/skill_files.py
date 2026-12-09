"""Render a skill's released files for the docs site's file viewer.

A skill's catalog page shows a file tree and a preview, the way AWS Quick shows
a skill's files: SKILL.md first, then the folders it uses. The files come from
the same rule the catalog's checksums use (scripts/asset_checksums.py), so the
viewer shows exactly the files that ship, without evals or tests.

Each file is rendered once, at build time, into an HTML fragment:

- Markdown is rendered with raw HTML turned off, so a file's own tags show as
  text and never run. SKILL.md's frontmatter shows as highlighted YAML.
- Code and data files are highlighted with Pygments, with the same CSS classes
  the site already styles.
- Images show as images, from a copy of the file next to its fragment.
- Anything else, or a text file too large to preview, shows a link to the file
  on GitHub.

The viewer loads a fragment only when someone opens that file.
"""

import html
import json
import re
from enum import StrEnum
from pathlib import Path, PurePosixPath

from markdown_it import MarkdownIt
from pydantic import BaseModel
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import TextLexer, get_lexer_for_filename
from pygments.util import ClassNotFound

from scripts.asset_checksums import PublishedFileRule, SkillManifest

MAIN_FILE = "SKILL.md"
MAX_PREVIEW_BYTES = 400_000
IMAGE_SUFFIXES = frozenset({".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp"})
MARKDOWN_SUFFIXES = frozenset({".md", ".markdown"})
FRONTMATTER_FENCE = "---"
HEADING_TAG = re.compile(r"<(/?)h([1-6])>")
FILE_HEADING_OFFSET = 2
MAX_HEADING_LEVEL = 6


class FileKind(StrEnum):
    MARKDOWN = "markdown"
    CODE = "code"
    IMAGE = "image"
    UNAVAILABLE = "unavailable"


class SkillFile(BaseModel):
    """One released file: its path in the skill and its contents."""

    path: str
    content: bytes


class RenderedFile(BaseModel):
    """What the viewer needs for one file."""

    path: str
    kind: FileKind
    size: int
    fragment: str


class SkillFileReader:
    """Reads the files a skill releases, SKILL.md first (I/O)."""

    def __init__(self, manifest: SkillManifest) -> None:
        self.manifest = manifest

    def read(self, skill_dir: Path) -> list[SkillFile]:
        """Return each released file, with SKILL.md first and the rest by path."""
        collected = self.manifest.collect(skill_dir)
        main = skill_dir / MAIN_FILE
        if main.is_file():
            collected[MAIN_FILE] = main.read_bytes()
        paths = sorted(collected, key=lambda path: (path != MAIN_FILE, path.lower()))
        return [SkillFile(path=path, content=collected[path]) for path in paths]


class SkillFileRenderer:
    """Turns one file into a safe HTML fragment for the viewer (pure)."""

    def __init__(self, markdown: MarkdownIt, formatter: HtmlFormatter) -> None:
        self.markdown = markdown
        self.formatter = formatter

    def render(
        self, skill_file: SkillFile, source_url: str, known_paths: frozenset[str]
    ) -> RenderedFile:
        """Return the file's kind, size, and fragment.

        A Markdown link to another of the skill's files opens that file in the
        viewer, and points to the file on GitHub for readers without JavaScript.
        """
        suffix = Path(skill_file.path).suffix.lower()
        size = len(skill_file.content)
        if suffix in IMAGE_SUFFIXES:
            return self._image(skill_file, size)
        text = self._text(skill_file.content)
        if text is None or size > MAX_PREVIEW_BYTES:
            return self._unavailable(skill_file, size, source_url)
        if suffix in MARKDOWN_SUFFIXES:
            return RenderedFile(
                path=skill_file.path,
                kind=FileKind.MARKDOWN,
                size=size,
                fragment=self._markdown(text, skill_file.path, source_url, known_paths),
            )
        return RenderedFile(
            path=skill_file.path,
            kind=FileKind.CODE,
            size=size,
            fragment=self._code(skill_file.path, text),
        )

    def _markdown(
        self, text: str, path: str, source_url: str, known_paths: frozenset[str]
    ) -> str:
        frontmatter, body = _split_frontmatter_text(text)
        tokens = self.markdown.parse(body)
        for token in _inline_children(tokens):
            if token.type != "link_open":
                continue
            target = _skill_relative(path, str(token.attrGet("href") or ""))
            if target in known_paths:
                token.attrSet("href", f"{source_url}/{target}")
                token.attrSet("data-skill-file", target)
        parts = []
        if frontmatter:
            parts.append(self._code("frontmatter.yaml", frontmatter))
        rendered = self.markdown.renderer.render(tokens, self.markdown.options, {})
        parts.append(_headings_as_aria(rendered))
        return "".join(parts)

    def _code(self, path: str, text: str) -> str:
        try:
            lexer = get_lexer_for_filename(path, stripnl=False)
        except ClassNotFound:
            lexer = TextLexer(stripnl=False)
        return highlight(text, lexer, self.formatter)

    def _image(self, skill_file: SkillFile, size: int) -> RenderedFile:
        name = html.escape(Path(skill_file.path).name)
        return RenderedFile(
            path=skill_file.path,
            kind=FileKind.IMAGE,
            size=size,
            fragment=f'<img class="skill-file-image" src="{name}" alt="{name}">',
        )

    def _unavailable(self, skill_file: SkillFile, size: int, url: str) -> RenderedFile:
        link = html.escape(f"{url}/{skill_file.path}", quote=True)
        return RenderedFile(
            path=skill_file.path,
            kind=FileKind.UNAVAILABLE,
            size=size,
            fragment=(
                '<p class="skill-file-unavailable">This file can\'t be previewed '
                f'here. <a href="{link}">Open it on GitHub</a>.</p>'
            ),
        )

    def _text(self, content: bytes) -> str | None:
        try:
            return content.decode("utf-8")
        except UnicodeDecodeError:
            return None


class SkillFileBundle(BaseModel):
    """Everything the viewer serves for one skill, keyed by path under its folder."""

    files: list[RenderedFile]
    outputs: dict[str, bytes]


class SkillFileBundler:
    """Renders every released file of a skill into the viewer's output files."""

    def __init__(self, reader: SkillFileReader, renderer: SkillFileRenderer) -> None:
        self.reader = reader
        self.renderer = renderer

    def bundle(self, skill_dir: Path, source_url: str) -> SkillFileBundle:
        """Return each file's rendering, and the outputs to write for the viewer.

        Each file gets a JSON fragment at `<path>.json`. An image is also copied
        as `<path>`, which its fragment's image points to.
        """
        rendered = []
        outputs: dict[str, bytes] = {}
        skill_files = self.reader.read(skill_dir)
        known_paths = frozenset(skill_file.path for skill_file in skill_files)
        for skill_file in skill_files:
            result = self.renderer.render(skill_file, source_url, known_paths)
            rendered.append(result)
            outputs[f"{skill_file.path}.json"] = json.dumps(
                {"path": result.path, "kind": result.kind, "html": result.fragment}
            ).encode("utf-8")
            if result.kind is FileKind.IMAGE:
                outputs[skill_file.path] = skill_file.content
        return SkillFileBundle(files=rendered, outputs=outputs)


def _headings_as_aria(rendered: str) -> str:
    """Turn a file's headings into ARIA headings.

    A file's own headings would otherwise join the page's table of contents.
    As `role="heading"` elements, screen readers still read them as headings,
    one level below the viewer's own heading.
    """

    def replace(match: re.Match[str]) -> str:
        closing, level = match.group(1), int(match.group(2))
        if closing:
            return "</div>"
        aria_level = min(level + FILE_HEADING_OFFSET, MAX_HEADING_LEVEL)
        return (
            f'<div class="skill-file-heading skill-file-h{level}" role="heading" '
            f'aria-level="{aria_level}">'
        )

    return HEADING_TAG.sub(replace, rendered)


def _inline_children(tokens: list) -> list:
    return [child for token in tokens for child in (token.children or [])]


def _skill_relative(from_path: str, href: str) -> str:
    """The skill-relative path a relative link points to, or "" for any other link."""
    target = href.split("#", 1)[0].split("?", 1)[0]
    if not target or "://" in target or target.startswith(("/", "mailto:")):
        return ""
    parts: list[str] = list(PurePosixPath(from_path).parent.parts)
    for part in PurePosixPath(target).parts:
        if part == "..":
            if not parts:
                return ""
            parts.pop()
        elif part != ".":
            parts.append(part)
    return "/".join(parts)


def _split_frontmatter_text(text: str) -> tuple[str, str]:
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != FRONTMATTER_FENCE:
        return "", text
    for index, line in enumerate(lines[1:], start=1):
        if line.rstrip("\r\n") == FRONTMATTER_FENCE:
            return "".join(lines[1:index]), "".join(lines[index + 1 :])
    return "", text


def build_skill_file_bundler() -> SkillFileBundler:
    """Composition root: construct and wire the file bundler."""
    return SkillFileBundler(
        reader=SkillFileReader(manifest=SkillManifest(file_rule=PublishedFileRule())),
        renderer=SkillFileRenderer(
            markdown=MarkdownIt("commonmark", {"html": False}).enable("table"),
            formatter=HtmlFormatter(cssclass="highlight", wrapcode=True),
        ),
    )
