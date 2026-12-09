"""Macros for the docs site.

`skill_catalog()` lists every released skill and plugin from catalog.json, in a
Roles section and an Industries section, with one table for each role or
industry. Each row links to the item's generated page under catalog/, which
scripts/catalog_pages.py writes before the build.
"""

import json
import re
from pathlib import Path

import yaml
from pydantic import BaseModel

FRONTMATTER = re.compile(r"^---\s*\n(.+?)\n---", re.DOTALL)
DESCRIPTION_LENGTH = 140
SECTIONS = (("roles", "Roles"), ("industries", "Industries"))


class CatalogRow(BaseModel):
    name: str
    asset_type: str
    description: str
    page: str


class CatalogGroup(BaseModel):
    name: str
    rows: list[CatalogRow]


class CatalogSection(BaseModel):
    name: str
    groups: list[CatalogGroup]


class CatalogListing:
    """Reads catalog.json into a Roles section and an Industries section."""

    def __init__(self, project_dir: Path) -> None:
        self.project_dir = project_dir

    def sections(self) -> list[CatalogSection]:
        """Return each section that has assets, with its groups in catalog order."""
        catalog = json.loads(
            (self.project_dir / "catalog.json").read_text(encoding="utf-8")
        )
        sections = []
        for key, title in SECTIONS:
            groups = []
            for group in catalog.get(key, []):
                rows = [self._row(asset) for asset in group.get("assets", [])]
                if rows:
                    groups.append(CatalogGroup(name=group["name"], rows=rows))
            if groups:
                sections.append(CatalogSection(name=title, groups=groups))
        return sections

    def _row(self, asset: dict) -> CatalogRow:
        folder = self.project_dir / asset["path"]
        if asset["type"] == "plugin":
            manifest = json.loads((folder / "plugin.json").read_text(encoding="utf-8"))
            name = manifest.get("displayName") or folder.name
            description = manifest.get("description", "")
        else:
            frontmatter = _frontmatter(folder / "SKILL.md")
            name = frontmatter.get("display_name") or folder.name
            description = frontmatter.get("description", "")
        return CatalogRow(
            name=name,
            asset_type=asset["type"],
            description=str(description),
            page=f"catalog/{asset['type']}s/{folder.name}.md",
        )


class CatalogTableRenderer:
    """Renders each section as a heading with one table per group under it."""

    def render(self, sections: list[CatalogSection]) -> str:
        """Return the sections, with level-3 section and level-4 group headings."""
        parts = []
        for section in sections:
            parts.append(f"### {section.name}")
            parts.extend(self._table(group) for group in section.groups)
        return "\n\n".join(parts)

    def _table(self, group: CatalogGroup) -> str:
        lines = [
            f"#### {group.name}\n",
            "| Name | Type | Description |",
            "| --- | --- | --- |",
        ]
        for row in group.rows:
            lines.append(
                f"| [{_cell(row.name)}]({row.page}) | {row.asset_type.capitalize()}"
                f" | {_cell(_truncate(row.description))} |"
            )
        return "\n".join(lines)


def _frontmatter(path: Path) -> dict:
    match = FRONTMATTER.match(path.read_text(encoding="utf-8"))
    if not match:
        return {}
    try:
        return yaml.safe_load(match.group(1)) or {}
    except yaml.YAMLError:
        return {}


def _truncate(text: str) -> str:
    text = " ".join(text.split())
    if len(text) <= DESCRIPTION_LENGTH:
        return text
    return text[: DESCRIPTION_LENGTH - 1].rstrip() + "…"


def _cell(text: str) -> str:
    return text.replace("|", "\\|")


def define_env(env):
    listing = CatalogListing(project_dir=Path(__file__).resolve().parent.parent)
    renderer = CatalogTableRenderer()

    @env.macro
    def skill_catalog() -> str:
        return renderer.render(listing.sections())
