"""Generate one docs page for each skill and plugin in the catalog.

The docs site's "Search the catalog" page searches these pages with Pagefind.
Each page shows the item's name, its details as tags, its description,
connectors, and how to install it. A skill page also shows the Pre-requisites
section of its README, copied as written, and a viewer for the files it ships
(scripts/skill_files.py). Each page tags its filter values for Pagefind, and
only the page body is indexed.

The pages and the viewer's files are written to docs/catalog/, which is
generated and gitignored. Run before the docs build:

    uv run python -m scripts.catalog_pages
"""

import json
import re
import shutil
import sys
from enum import StrEnum
from pathlib import Path

import click
import yaml
from loguru import logger
from pydantic import BaseModel

from scripts.skill_files import (
    SkillFileBundle,
    SkillFileBundler,
    build_skill_file_bundler,
)

REPO_URL = "https://github.com/Amazon-Quick/amazon-quick-official-catalog"
CATALOG_FILE = "catalog.json"
CONNECTOR_NAMES_FILE = "scripts/connector_names.json"
OUTPUT_DIR = "docs/catalog"
README_PATH = "assets/README.md"
DEFAULT_PUBLISHER = "AWS"
THIRD_PARTY = "THIRD_PARTY"
FRONTMATTER = re.compile(r"^---\s*\n(.*?)\n---\s*\n?(.*)\Z", re.DOTALL)
PREREQUISITES = re.compile(
    r"^##\s*Pre-?requisites\s*$(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL | re.I
)
BULLET = re.compile(r"^\s*[-*]\s+\**([^(*:\n]+?)\**\s*\(([^)]*)\)", re.MULTILINE)
CUSTOM_CONNECTOR_TYPES = frozenset(
    {
        "CLOUD_CONNECTOR_CUSTOM_MCP",
        "CLOUD_CONNECTOR_CUSTOM_OPENAPI",
        "LOCAL_CONNECTOR_MCP_LOCAL",
        "LOCAL_CONNECTOR_MCP_REMOTE",
    }
)
NO_CONNECTOR = frozenset({"", "none", "n/a", "-", "—"})
# Pagefind weights (0 to 10, default 1). A search for an item's name should
# find that item first, so its name and description count for more than the
# words in its instructions, which mention many other skills and topics.
TITLE_WEIGHT = 10
DESCRIPTION_WEIGHT = 5
FILES_WEIGHT = 0.5
# catalog.json priority runs from 0 to 999 (catalog.schema.json). An item
# without one sorts after every item that has one.
MAX_PRIORITY = 999
NO_PRIORITY = -1
# Search engines show about this many characters of a meta description.
META_DESCRIPTION_LENGTH = 155
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")
CONNECTOR_WORDS = ("connector", "mcp")
EXAMPLES = re.compile(r"\(for example,?\s*([^)]*)\)", re.I)
LIST_SEPARATOR = re.compile(r",\s*|\s+or\s+|\s+and\s+")
OWNER_PREFIX = re.compile(r"^(your|a|an|the)\s+", re.I)
VAGUE = re.compile(r"\b(you|enable|onboarding|any)\b", re.I)
INDIRECT = "reached through"


class AssetType(StrEnum):
    SKILL = "skill"
    PLUGIN = "plugin"

    @property
    def label(self) -> str:
        return self.value.capitalize()


class GroupKind(StrEnum):
    ROLE = "role"
    INDUSTRY = "industry"

    @property
    def label(self) -> str:
        return self.value.capitalize()


class CatalogEntry(BaseModel):
    path: str
    asset_type: AssetType
    group_kind: GroupKind
    group_name: str
    company: str = ""
    priority: int | None = None

    @property
    def folder_name(self) -> str:
        return Path(self.path).name


class CatalogPage(BaseModel):
    """One generated page: where it goes, what it says, and the files it serves."""

    relative_path: str
    markdown: str
    assets: dict[str, bytes] = {}


class ConnectorNameBook:
    """Turns connector types and free-text connector names into display names."""

    def __init__(self, names_by_type: dict[str, str]) -> None:
        self.names_by_type = names_by_type

    def name_for(self, connector: str) -> str:
        """Return the display name for a type or a written name.

        A ConnectorType value gets its name, or the type value when it has none.
        A written name, such as "Outlook", becomes the one display name that
        contains it as a word, such as "Microsoft Outlook", and stays as written
        when no name or more than one name matches.
        """
        if connector in self.names_by_type:
            return self.names_by_type[connector] or connector
        wanted = connector.strip().lower()
        names = {name for name in self.names_by_type.values() if name}
        exact = [name for name in names if name.lower() == wanted]
        if exact:
            return exact[0]
        pattern = re.compile(rf"\b{re.escape(wanted)}\b")
        matches = [name for name in names if pattern.search(name.lower())]
        return matches[0] if len(matches) == 1 else connector.strip()

    def names_in(self, written: str) -> list[str]:
        """Return each connector a written entry names, as display names.

        "Slack or Microsoft Teams" and "Email (for example, Outlook or Gmail)"
        name two connectors each. A phrase that names none, such as "the action
        connectors you enable", returns nothing.
        """
        example = EXAMPLES.search(written)
        text = example.group(1) if example else written
        names = []
        for part in LIST_SEPARATOR.split(text):
            part = OWNER_PREFIX.sub("", part).strip(" .")
            if part and not VAGUE.search(part):
                names.append(self.name_for(part))
        return names


class ReadmeConnectorParser:
    """Reads the connectors a skill's README lists under Pre-requisites."""

    def __init__(self, name_book: ConnectorNameBook) -> None:
        self.name_book = name_book

    def parse(self, readme: str) -> list[str]:
        """Return the connector display names, in README order, without repeats."""
        section = PREREQUISITES.search(readme)
        if not section:
            return []
        body = section.group(1)
        found = self._from_table(body) or self._from_bullets(body)
        return list(dict.fromkeys(found))

    def _from_table(self, body: str) -> list[str]:
        rows = [line for line in body.splitlines() if line.strip().startswith("|")]
        if len(rows) < 2:  # noqa: PLR2004 - a header row and a divider row
            return []
        header = [cell.lower() for cell in self._cells(rows[0])]
        if "dependency" not in header or "type" not in header:
            return []
        name_at = header.index("dependency")
        type_at = header.index("type")
        connector_at = header.index("connector") if "connector" in header else None
        names = []
        for row in rows[2:]:
            cells = self._cells(row)
            if len(cells) <= max(name_at, type_at):
                continue
            name = self._table_connector(cells, name_at, type_at, connector_at)
            names.extend(name)
        return names

    def _table_connector(
        self, cells: list[str], name_at: int, type_at: int, connector_at: int | None
    ) -> list[str]:
        kind = cells[type_at].strip("`")
        if kind in self.name_book.names_by_type:
            return [self.name_book.name_for(kind)]
        is_connector = kind in CUSTOM_CONNECTOR_TYPES or any(
            word in kind.lower() for word in CONNECTOR_WORDS
        )
        if not is_connector:
            return []
        written = cells[name_at]
        if connector_at is not None and connector_at < len(cells):
            named = cells[connector_at].strip("`")
            if named.lower().startswith(INDIRECT):
                return []
            if named.lower() not in NO_CONNECTOR:
                written = named
        return self.name_book.names_in(self._plain(written))

    def _from_bullets(self, body: str) -> list[str]:
        names = []
        for match in BULLET.finditer(body):
            name, details = match.group(1), match.group(2).lower()
            if any(word in details for word in CONNECTOR_WORDS):
                names.extend(self.name_book.names_in(self._plain(name)))
        return names

    def _cells(self, row: str) -> list[str]:
        return [cell.strip() for cell in row.strip().strip("|").split("|")]

    def _plain(self, text: str) -> str:
        text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
        return text.replace("*", "").replace("`", "").strip()


class CatalogReader:
    """Reads the released skills and plugins and their role or industry."""

    def __init__(self, project_dir: Path) -> None:
        self.project_dir = project_dir

    def read(self) -> list[CatalogEntry]:
        """Return every released asset, in catalog order, with its group."""
        catalog = json.loads(
            (self.project_dir / CATALOG_FILE).read_text(encoding="utf-8")
        )
        groups = self._groups(catalog)
        entries = []
        for category in catalog["categories"]:
            for asset in category["assets"]:
                kind, name = groups[asset["path"]]
                entries.append(
                    CatalogEntry(
                        path=asset["path"],
                        asset_type=AssetType(asset["type"]),
                        group_kind=kind,
                        group_name=name,
                        company=self._company(asset),
                        priority=asset.get("priority"),
                    )
                )
        return entries

    def _groups(self, catalog: dict) -> dict[str, tuple[GroupKind, str]]:
        groups = {}
        for kind, key in (
            (GroupKind.ROLE, "roles"),
            (GroupKind.INDUSTRY, "industries"),
        ):
            for group in catalog[key]:
                for asset in group["assets"]:
                    groups[asset["path"]] = (kind, group["name"])
        return groups

    def _company(self, asset: dict) -> str:
        if asset.get("publisher_type") == THIRD_PARTY:
            return asset.get("company", "")
        return ""


class SkillPageRenderer:
    """Renders the page for one skill, with its file viewer."""

    def __init__(
        self,
        project_dir: Path,
        connector_parser: ReadmeConnectorParser,
        file_bundler: SkillFileBundler,
    ) -> None:
        self.project_dir = project_dir
        self.connector_parser = connector_parser
        self.file_bundler = file_bundler

    def render(self, entry: CatalogEntry) -> CatalogPage:
        """Return the skill's page and the viewer's files."""
        skill_dir = self.project_dir / entry.path
        frontmatter, _ = _split_frontmatter(
            (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        )
        readme_file = skill_dir / README_PATH
        readme = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""
        name = frontmatter.get("display_name") or entry.folder_name
        publisher = frontmatter.get("author") or entry.company or DEFAULT_PUBLISHER
        connectors = self.connector_parser.parse(readme)
        source_url = f"{REPO_URL}/blob/main/{entry.path}"
        bundle = self.file_bundler.bundle(skill_dir, source_url)
        updated = str(frontmatter.get("last_updated", ""))
        sections = [
            _header(name, entry, publisher, connectors),
            _description(frontmatter.get("description", "")),
            _tags(entry, publisher, ("Updated", updated)),
            _source_link(entry),
            _connector_section(connectors),
            _viewer(entry, bundle),
            "</div>",
        ]
        return CatalogPage(
            relative_path=f"skills/{entry.folder_name}.md",
            markdown=_page(name, frontmatter.get("description", ""), sections),
            assets={
                f"files/{entry.folder_name}/{path}": content
                for path, content in bundle.outputs.items()
            },
        )


class PluginPageRenderer:
    """Renders the page for one plugin."""

    def __init__(self, project_dir: Path, name_book: ConnectorNameBook) -> None:
        self.project_dir = project_dir
        self.name_book = name_book

    def render(self, entry: CatalogEntry) -> CatalogPage:
        """Return the plugin's page."""
        manifest = json.loads(
            (self.project_dir / entry.path / "plugin.json").read_text(encoding="utf-8")
        )
        name = manifest.get("displayName") or entry.folder_name
        author = manifest.get("author", {}).get("name", "")
        publisher = author or entry.company or DEFAULT_PUBLISHER
        connectors = list(
            dict.fromkeys(
                self.name_book.name_for(slot["type"])
                for slot in manifest.get("connectors", [])
            )
        )
        skills = "\n".join(
            f"- [{self._skill_name(path)}](../skills/{Path(path).name}.md)"
            for path in manifest.get("skills", [])
        )
        sections = [
            _header(name, entry, publisher, connectors),
            _description(manifest.get("description", "")),
            _tags(entry, publisher, ("Version", str(manifest.get("version", "")))),
            _source_link(entry),
            _connector_section(connectors),
            "## Skills in this plugin\n\n"
            "Installing the plugin installs each of these skills.\n\n" + skills,
            "</div>",
        ]
        return CatalogPage(
            relative_path=f"plugins/{entry.folder_name}.md",
            markdown=_page(name, manifest.get("description", ""), sections),
        )

    def _skill_name(self, path: str) -> str:
        skill_file = self.project_dir / "skills" / path / "SKILL.md"
        if not skill_file.exists():
            return Path(path).name
        frontmatter, _ = _split_frontmatter(skill_file.read_text(encoding="utf-8"))
        return frontmatter.get("display_name") or Path(path).name


class CatalogPageWriter:
    """Replaces the generated pages folder with a new set of pages."""

    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir

    def write(self, pages: list[CatalogPage]) -> None:
        """Delete the old generated pages and write these ones and their files."""
        if self.output_dir.exists():
            shutil.rmtree(self.output_dir)
        for page in pages:
            self._write_bytes(page.relative_path, page.markdown.encode("utf-8"))
            for relative_path, content in page.assets.items():
                self._write_bytes(relative_path, content)

    def _write_bytes(self, relative_path: str, content: bytes) -> None:
        target = self.output_dir / relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)


class CatalogPagesBuilder:
    """Builds and writes a page for every released skill and plugin."""

    def __init__(
        self,
        reader: CatalogReader,
        skill_renderer: SkillPageRenderer,
        plugin_renderer: PluginPageRenderer,
        writer: CatalogPageWriter,
    ) -> None:
        self.reader = reader
        self.skill_renderer = skill_renderer
        self.plugin_renderer = plugin_renderer
        self.writer = writer

    def build(self) -> list[CatalogPage]:
        """Write the pages and return them."""
        pages = []
        for entry in self.reader.read():
            match entry.asset_type:
                case AssetType.SKILL:
                    pages.append(self.skill_renderer.render(entry))
                case AssetType.PLUGIN:
                    pages.append(self.plugin_renderer.render(entry))
        self.writer.write(pages)
        return pages


def _split_frontmatter(text: str) -> tuple[dict, str]:
    match = FRONTMATTER.match(text)
    if not match:
        return {}, text
    return yaml.safe_load(match.group(1)) or {}, match.group(2).strip()


def _page(title: str, description: str, sections: list[str]) -> str:
    frontmatter = yaml.safe_dump(
        {
            "title": title,
            "description": _meta_description(description),
            "render_macros": False,
        },
        allow_unicode=True,
        sort_keys=False,
        width=10_000,
    )
    body = "\n\n".join(section for section in sections if section)
    return f"---\n{frontmatter}---\n\n{body}\n"


def _meta_description(text: str) -> str:
    """The page's meta description: whole sentences that fit in a search result.

    Search engines show about the first 155 characters of a description, so
    this keeps as many whole sentences as fit and, when even the first sentence
    is longer, cuts it at a word and ends it with an ellipsis.
    """
    flat = " ".join(str(text).split())
    if len(flat) <= META_DESCRIPTION_LENGTH:
        return flat
    kept = ""
    for sentence in SENTENCE_END.split(flat):
        candidate = f"{kept} {sentence}".strip()
        if len(candidate) > META_DESCRIPTION_LENGTH:
            break
        kept = candidate
    if kept:
        return kept
    cut = flat[: META_DESCRIPTION_LENGTH - 1].rsplit(" ", 1)[0]
    return cut.rstrip(",;:—-") + "…"


def _header(name: str, entry: CatalogEntry, publisher: str, connectors: list[str]):
    tags = [
        f'<span data-pagefind-filter="type" hidden>{entry.asset_type.label}</span>',
        f'<span data-pagefind-filter="{entry.group_kind.value}" hidden>'
        f"{_html(entry.group_name)}</span>",
        f'<span data-pagefind-filter="publisher" hidden>{_html(publisher)}</span>',
        f'<span data-pagefind-sort="catalog" hidden>{_html(_catalog_order(entry, name))}</span>',
        *(
            f'<span data-pagefind-filter="connector" hidden>{_html(name)}</span>'
            for name in connectors
        ),
    ]
    return (
        '<div data-pagefind-body markdown="1">\n\n'
        "[← Back to Search the catalog](../../skill-catalog.md)"
        '{ .catalog-back data-pagefind-ignore="all" }\n\n# '
        + name
        + f' {{ data-pagefind-weight="{TITLE_WEIGHT}" }}'
        + '\n\n<div data-pagefind-ignore="index">'
        + "".join(tags)
        + "</div>"
    )


def _tags(entry: CatalogEntry, publisher: str, extra: tuple[str, str]) -> str:
    """The item's details as a row of rounded, read-only tags.

    Each tag shows its label in muted text before the value, so the meaning
    never depends on color alone.
    """
    details = [
        ("Type", entry.asset_type.label),
        ("Publisher", publisher),
        (entry.group_kind.label, entry.group_name),
    ]
    label, value = extra
    if value.strip():
        details.append((label, value.strip()))
    items = "".join(
        f'<li class="catalog-tag"><span class="catalog-tag-label">{_html(name)}</span>'
        f" {_html(text)}</li>"
        for name, text in details
    )
    return f'<ul class="catalog-tags" aria-label="Details">{items}</ul>'


def _connector_section(connectors: list[str]) -> str:
    if not connectors:
        return ""
    items = "".join(
        f'<li class="catalog-tag">{_html(name)}</li>' for name in connectors
    )
    return (
        "## Connectors\n\nIt works with these connectors.\n\n"
        f'<ul class="catalog-tags" aria-label="Connectors">{items}</ul>'
    )


def _viewer(entry: CatalogEntry, bundle: SkillFileBundle) -> str:
    """The skill's files as a tree beside a preview, with SKILL.md open.

    SKILL.md's preview is in the page itself, so it's indexed for search and
    readable without JavaScript. Every other file loads when it's chosen.
    """
    main = bundle.files[0]
    tree = _file_tree([rendered.path for rendered in bundle.files])
    base = f"../../files/{entry.folder_name}/"
    return (
        "## Files\n\n"
        "These are the files the skill ships with. Choose a file to preview it.\n\n"
        f'<div class="skill-viewer" data-files-base="{_attr(base)}" markdown="0">'
        '<nav class="skill-viewer-tree" aria-label="Skill files">'
        f"{tree}</nav>"
        '<section class="skill-viewer-preview" aria-live="polite">'
        f'<p class="skill-viewer-path">{_html(main.path)}</p>'
        f'<div class="skill-viewer-body" data-pagefind-weight="{FILES_WEIGHT}">'
        f"{main.fragment}</div>"
        "</section></div>"
    )


def _file_tree(paths: list[str]) -> str:
    root: dict = {}
    for path in paths:
        node = root
        *folders, name = path.split("/")
        for folder in folders:
            node = node.setdefault(folder + "/", {})
        node[name] = path
    return _tree_list(root)


def _tree_list(node: dict) -> str:
    folders = sorted(
        (key, value) for key, value in node.items() if isinstance(value, dict)
    )
    files = [(key, value) for key, value in node.items() if isinstance(value, str)]
    items = []
    for name, path in files:
        current = ' aria-current="true"' if path == "SKILL.md" else ""
        items.append(
            f'<li><button type="button" class="skill-viewer-file" '
            f'data-path="{_attr(path)}"{current}>{_html(name)}</button></li>'
        )
    for name, children in folders:
        items.append(
            f"<li><details open><summary>{_html(name)}</summary>"
            f"{_tree_list(children)}</details></li>"
        )
    return f"<ul>{''.join(items)}</ul>"


def _attr(text: str) -> str:
    return _html(text).replace('"', "&quot;")


def _catalog_order(entry: CatalogEntry, name: str) -> str:
    """The key that lists items the way AWS Quick's Official row does.

    A higher catalog.json priority comes first, and items with the same
    priority, or none, follow in alphabetical order. Pagefind compares the keys
    as text, so the rank is zero-padded.
    """
    priority = entry.priority if entry.priority is not None else NO_PRIORITY
    rank = MAX_PRIORITY - priority
    return f"{rank:0{len(str(MAX_PRIORITY - NO_PRIORITY))}d} {name.casefold()}"


def _source_link(entry: CatalogEntry) -> str:
    source = f"{REPO_URL}/tree/main/{entry.path}"
    return f"[View on GitHub]({source}){{ .md-button .catalog-source }}"


def _description(text: str) -> str:
    """The item's description, also stored as the search result's summary."""
    return (
        " ".join(str(text).split())
        + f'\n{{ data-pagefind-meta="description" data-pagefind-weight="{DESCRIPTION_WEIGHT}" }}'
    )


def _html(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build_catalog_pages_builder(project_dir: Path) -> CatalogPagesBuilder:
    """Composition root: construct and wire the page builder."""
    names = json.loads(
        (project_dir / CONNECTOR_NAMES_FILE).read_text(encoding="utf-8")
    )["connector_types"]
    name_book = ConnectorNameBook(
        names_by_type={entry["type"]: entry.get("name", "") for entry in names}
    )
    return CatalogPagesBuilder(
        reader=CatalogReader(project_dir=project_dir),
        skill_renderer=SkillPageRenderer(
            project_dir=project_dir,
            connector_parser=ReadmeConnectorParser(name_book=name_book),
            file_bundler=build_skill_file_bundler(),
        ),
        plugin_renderer=PluginPageRenderer(
            project_dir=project_dir, name_book=name_book
        ),
        writer=CatalogPageWriter(output_dir=project_dir / OUTPUT_DIR),
    )


@click.command()
def main() -> None:
    """Write a docs page for every released skill and plugin."""
    logger.remove()
    logger.add(sys.stderr, level="INFO")
    builder = build_catalog_pages_builder(Path(__file__).resolve().parent.parent)
    pages = builder.build()
    logger.success(f"Wrote {len(pages)} catalog pages to {OUTPUT_DIR}/.")


if __name__ == "__main__":
    main()
