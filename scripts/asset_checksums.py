"""Per-asset checksums for the AWS Quick Official Catalog.

Computes a deterministic SHA-256 content digest for each skill and plugin and
records it where a consumer can verify it:

  - ``SKILL.md`` frontmatter: ``checksum: "sha256:<hex>"`` for every skill on
    disk, so the digest travels with the skill when it is installed on its own.
  - ``catalog.json``: a ``checksum`` field on each skill and plugin asset, so a
    consumer can verify every shipped asset and see which one changed from the
    single catalog manifest.

A plugin's digest covers the files in its own folder (plugin.json, assets/,
and any other files). The skills it installs keep their own checksums, so a
skill change shows on that skill's entry, not on every plugin that installs it.

The per-skill algorithm matches the skill-architect skill's create_checksum.py
exactly, so a skill authored there produces the same digest the catalog expects:
files are keyed by POSIX relative path, each contributes a ``relpath\\tsha256``
line to a manifest, and the manifest is hashed. ``evals/``, ``tests/``, caches,
``.pyc``, and ``.DS_Store`` are excluded, mirroring the release surface
(.releaseignore ``**/evals/``); SKILL.md contributes its content with the
checksum line removed, so re-writing is idempotent. Plugins use the same
digest and exclusions over every file in the plugin folder.

Every skill on disk receives a SKILL.md checksum for uniform self-integrity;
catalog.json lists the published skills and plugins.

Written by the ``fix`` flow and verified by the build:

  - Write:  uv run python -m scripts.asset_checksums
  - Verify: uv run python -m scripts.asset_checksums --check

In ``--check`` mode every stored value is recomputed from disk and compared;
any mismatch, missing value, or catalog path that does not resolve on disk fails
the build, so a change that was not accompanied by a checksum regeneration is
caught in CI.
"""

import hashlib
import json
import re
import sys
from collections.abc import Iterator
from enum import StrEnum
from pathlib import Path

import click
from loguru import logger
from pydantic import BaseModel

CATALOG_FILE = "catalog.json"
SKILLS_DIR = "skills"
SKILL_FILE = "SKILL.md"
ASSET_CHECKSUM_KEY = "checksum"
DIGEST_PREFIX = "sha256"
INDENT = 2

# Per-skill manifest surface — identical to skill-architect's create_checksum.py.
INCLUDE_ROOT_FILES = ("SKILL.md", "README.md")
INCLUDE_DIRS = ("scripts", "references", "assets")
EXCLUDE_DIR_NAMES = frozenset({"evals", "tests", "__pycache__", ".git"})
EXCLUDE_SUFFIXES = frozenset({".pyc"})
EXCLUDE_NAMES = frozenset({".DS_Store"})
TEST_FILE_RE = re.compile(r"^test_.*\.py$")

# The checksum line's content is stripped from SKILL.md before hashing so writing
# the digest back never changes it (idempotent). The line's newline is preserved,
# matching skill-architect's create_checksum.py exactly, so the catalog and the
# validator compute the identical digest.
CHECKSUM_LINE_RE = re.compile(r"^checksum\s*:\s*.*$", re.M)
# Removes the whole line, newline included, so a SKILL.md hashes the same before
# and after the checksum line is first inserted.
CHECKSUM_STRIP_RE = re.compile(r"^checksum\s*:.*\n?", re.M)
CHECKSUM_VALUE_RE = re.compile(r'^checksum\s*:\s*"?(sha256:[0-9a-f]{64})"?\s*$', re.M)


class AssetType(StrEnum):
    """The catalog.json asset types that carry a checksum."""

    SKILL = "skill"
    PLUGIN = "plugin"


class FileInclusionRequest(BaseModel):
    """A file found under an asset folder, and the folder it was found in."""

    path: Path
    asset_dir: Path


class PublishedFileRule:
    """Decides whether a file belongs to an asset's published surface (pure)."""

    def includes(self, request: FileInclusionRequest) -> bool:
        if not request.path.is_file():
            return False
        parts = set(request.path.relative_to(request.asset_dir).parts)
        if parts & EXCLUDE_DIR_NAMES:
            return False
        name = request.path.name
        if request.path.suffix in EXCLUDE_SUFFIXES or name in EXCLUDE_NAMES:
            return False
        return not TEST_FILE_RE.match(name)


class SkillManifest:
    """Reads a skill directory into a {relpath: content} manifest (I/O)."""

    def __init__(self, file_rule: PublishedFileRule) -> None:
        self.file_rule = file_rule

    def collect(self, skill_dir: Path) -> dict[str, bytes]:
        """Map each included file to its bytes, keyed by POSIX relative path."""
        manifest: dict[str, bytes] = {}
        for name in INCLUDE_ROOT_FILES:
            path = skill_dir / name
            if path.is_file():
                manifest[name] = self._root_content(path)
        for directory in INCLUDE_DIRS:
            base = skill_dir / directory
            if not base.is_dir():
                continue
            for path in sorted(base.rglob("*")):
                request = FileInclusionRequest(path=path, asset_dir=skill_dir)
                if self.file_rule.includes(request):
                    relpath = path.relative_to(skill_dir).as_posix()
                    manifest[relpath] = path.read_bytes()
        return manifest

    @staticmethod
    def _root_content(path: Path) -> bytes:
        """A root file's bytes; the root SKILL.md drops its checksum line."""
        if path.name == SKILL_FILE:
            stripped = CHECKSUM_STRIP_RE.sub(
                "", path.read_text(encoding="utf-8"), count=1
            )
            return stripped.encode("utf-8")
        return path.read_bytes()


class PluginManifest:
    """Reads every published file in a plugin directory into a manifest (I/O)."""

    def __init__(self, file_rule: PublishedFileRule) -> None:
        self.file_rule = file_rule

    def collect(self, plugin_dir: Path) -> dict[str, bytes]:
        """Map each included file to its bytes, keyed by POSIX relative path."""
        return {
            path.relative_to(plugin_dir).as_posix(): path.read_bytes()
            for path in sorted(plugin_dir.rglob("*"))
            if self.file_rule.includes(
                FileInclusionRequest(path=path, asset_dir=plugin_dir)
            )
        }


class ManifestDigest:
    """Hashes a supplied manifest into a deterministic digest (pure)."""

    def compute(self, manifest: dict[str, bytes]) -> str:
        """Return the order-independent digest of the manifest."""
        lines = [
            f"{relpath}\t{hashlib.sha256(content).hexdigest()}"
            for relpath, content in sorted(manifest.items())
        ]
        body = "\n".join(lines).encode("utf-8")
        return f"{DIGEST_PREFIX}:{hashlib.sha256(body).hexdigest()}"


class ChecksumRenderRequest(BaseModel):
    text: str
    digest: str


class ChecksumRenderer:
    """Inserts or replaces the checksum line in SKILL.md text (pure)."""

    def render(self, request: ChecksumRenderRequest) -> str:
        """Return SKILL.md text with checksum: "<digest>" set in frontmatter."""
        line = f'checksum: "{request.digest}"'
        if CHECKSUM_LINE_RE.search(request.text):
            return CHECKSUM_LINE_RE.sub(line, request.text, count=1)
        parts = request.text.split("---", 2)
        if len(parts) < 3:
            raise ValueError("SKILL.md has no frontmatter block")
        parts[1] = parts[1].rstrip("\n") + f"\n{line}\n"
        return "---".join(parts)


class ChecksumStatus(StrEnum):
    """Status of a checksum operation."""

    WRITTEN = "WRITTEN"
    MATCHED = "MATCHED"
    MISMATCHED = "MISMATCHED"


class ChecksumResponse(BaseModel):
    """Result of a checksum run.

    ``problems`` is empty on success; each entry is a human-readable drift or
    coverage issue found during ``--check``.
    """

    status: ChecksumStatus
    problems: list[str] = []


class SkillFrontmatterRequest(BaseModel):
    skill_dir: Path
    digest: str


class AssetChecksumService:
    """Computes and persists skill and plugin checksums."""

    def __init__(
        self,
        project_dir: Path,
        skill_manifest: SkillManifest,
        plugin_manifest: PluginManifest,
        digest: ManifestDigest,
        renderer: ChecksumRenderer,
    ) -> None:
        self.project_dir = project_dir
        self.skill_manifest = skill_manifest
        self.plugin_manifest = plugin_manifest
        self.digest = digest
        self.renderer = renderer

    def write(self) -> ChecksumResponse:
        """Write skill checksums into every SKILL.md, and asset checksums into catalog.json."""
        skill_digests = self._skill_digests()
        for skill_dir in self._iter_skill_dirs():
            self._write_frontmatter(
                SkillFrontmatterRequest(
                    skill_dir=skill_dir, digest=skill_digests[self._key(skill_dir)]
                )
            )

        catalog = self._load_catalog()
        for asset in self._assets(catalog):
            digest = self._asset_digest(asset)
            if digest is not None:
                asset[ASSET_CHECKSUM_KEY] = digest
        catalog_file = self.project_dir / CATALOG_FILE
        catalog_file.write_text(json.dumps(catalog, indent=INDENT) + "\n")
        return ChecksumResponse(status=ChecksumStatus.WRITTEN)

    def check(self) -> ChecksumResponse:
        """Recompute every checksum from disk and compare to stored values."""
        skill_digests = self._skill_digests()
        problems: list[str] = []

        for skill_dir in self._iter_skill_dirs():
            key = self._key(skill_dir)
            stored = self._read_frontmatter_checksum(skill_dir)
            if stored != skill_digests[key]:
                problems.append(
                    f"{key}: SKILL.md checksum {self._describe(stored)} "
                    f"!= computed {skill_digests[key]}"
                )

        for asset in self._assets(self._load_catalog()):
            path = asset["path"]
            computed = self._asset_digest(asset)
            if computed is None:
                problems.append(f"{path}: catalog lists it but it is not on disk")
                continue
            stored = asset.get(ASSET_CHECKSUM_KEY)
            if stored != computed:
                problems.append(
                    f"{path}: catalog.json checksum {self._describe(stored)} "
                    f"!= computed {computed}"
                )

        status = ChecksumStatus.MATCHED if not problems else ChecksumStatus.MISMATCHED
        return ChecksumResponse(status=status, problems=problems)

    def _asset_digest(self, asset: dict) -> str | None:
        """The digest of a catalog asset's folder, or None when it is not on disk."""
        asset_dir = self.project_dir / asset["path"]
        match AssetType(asset["type"]):
            case AssetType.SKILL:
                if not (asset_dir / SKILL_FILE).is_file():
                    return None
                return self.digest.compute(self.skill_manifest.collect(asset_dir))
            case AssetType.PLUGIN:
                if not asset_dir.is_dir():
                    return None
                return self.digest.compute(self.plugin_manifest.collect(asset_dir))

    def _skill_digests(self) -> dict[str, str]:
        """Map each on-disk skill's project-relative path to its digest."""
        return {
            self._key(skill_dir): self.digest.compute(
                self.skill_manifest.collect(skill_dir)
            )
            for skill_dir in self._iter_skill_dirs()
        }

    def _iter_skill_dirs(self) -> Iterator[Path]:
        """Yield every skill directory, supporting flat and categorized layouts.

        A directory directly under skills/ with a SKILL.md is a skill; otherwise
        it is treated as a category folder and its children are enumerated.
        """
        skills_dir = self.project_dir / SKILLS_DIR
        if not skills_dir.exists():
            return
        for entry in sorted(skills_dir.iterdir()):
            if not entry.is_dir():
                continue
            if (entry / SKILL_FILE).is_file():
                yield entry
            else:
                for child in sorted(entry.iterdir()):
                    if child.is_dir() and (child / SKILL_FILE).is_file():
                        yield child

    def _key(self, asset_dir: Path) -> str:
        """Return the asset's project-relative POSIX path (catalog asset key)."""
        return asset_dir.relative_to(self.project_dir).as_posix()

    def _write_frontmatter(self, request: SkillFrontmatterRequest) -> None:
        """Set the checksum line in a skill's SKILL.md frontmatter (idempotent)."""
        skill_md = request.skill_dir / SKILL_FILE
        rendered = self.renderer.render(
            ChecksumRenderRequest(
                text=skill_md.read_text(encoding="utf-8"), digest=request.digest
            )
        )
        skill_md.write_text(rendered, encoding="utf-8", newline="\n")

    @staticmethod
    def _read_frontmatter_checksum(skill_dir: Path) -> str | None:
        """Return the checksum stored in a skill's SKILL.md, or None."""
        text = (skill_dir / SKILL_FILE).read_text(encoding="utf-8")
        match = CHECKSUM_VALUE_RE.search(text)
        return match.group(1) if match else None

    @staticmethod
    def _assets(catalog: dict) -> Iterator[dict]:
        """Yield every skill and plugin asset entry across all catalog categories."""
        checksummed = {asset_type.value for asset_type in AssetType}
        for category in catalog.get("categories", []):
            for asset in category.get("assets", []):
                if asset.get("type") in checksummed:
                    yield asset

    @staticmethod
    def _describe(value: str | None) -> str:
        """Render a stored checksum for a message, naming absence explicitly."""
        return value if value else "MISSING"

    def _load_catalog(self) -> dict:
        """Load catalog.json as a dict."""
        catalog_file = self.project_dir / CATALOG_FILE
        return json.loads(catalog_file.read_text(encoding="utf-8"))


def build_checksum_service(project_dir: Path) -> AssetChecksumService:
    """Composition root: construct and wire the checksum service."""
    file_rule = PublishedFileRule()
    return AssetChecksumService(
        project_dir=project_dir,
        skill_manifest=SkillManifest(file_rule=file_rule),
        plugin_manifest=PluginManifest(file_rule=file_rule),
        digest=ManifestDigest(),
        renderer=ChecksumRenderer(),
    )


@click.command()
@click.option("--check", is_flag=True, help="Verify stored checksums without writing.")
def main(check: bool) -> None:
    """Write or verify the catalog's skill and plugin checksums."""
    logger.remove()
    logger.add(sys.stderr, level="INFO")

    service = build_checksum_service(Path(__file__).resolve().parent.parent)

    if not check:
        service.write()
        logger.success("Wrote skill and plugin checksums.")
        sys.exit(0)

    response = service.check()
    if response.status is ChecksumStatus.MATCHED:
        logger.success("All skill and plugin checksums match.")
        sys.exit(0)

    logger.error(
        f"Checksum drift ({len(response.problems)} issue(s)). "
        "Run 'uv run asset-checksums' to regenerate:"
    )
    for problem in response.problems:
        logger.error(f"  {problem}")
    sys.exit(1)


if __name__ == "__main__":
    main()
