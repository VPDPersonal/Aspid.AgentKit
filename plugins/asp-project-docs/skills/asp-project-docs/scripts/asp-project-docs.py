# /// script
# requires-python = ">=3.9"
# dependencies = ["PyYAML>=6.0.3,<7", "markdown-it-py>=3,<5"]
# ///
"""Find and check architecture, decisions, specs and design in the current checkout."""

import argparse
import re
import sys
from dataclasses import dataclass
from datetime import date
from functools import lru_cache
from graphlib import CycleError, TopologicalSorter
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Optional
from urllib.parse import unquote, urlsplit

import yaml
from markdown_it import MarkdownIt

ARCHITECTURE = Path("docs/architecture")
DESIGN = Path("docs/design")
DIRECTION = DESIGN / "art-direction.md"
KINDS = ("architecture", "adr", "spec", "guide", "ddr", "reference")
COMMON_STATUSES = ("accepted", "proposed", "superseded")
STATUSES = (*COMMON_STATUSES, "retired")


class MetadataLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        mapping = super().construct_mapping(node, deep)
        if len(mapping) != len(node.value):
            raise ValueError("duplicate YAML key")
        return mapping


def relative_path(value):
    path = PurePosixPath(value.replace("\\", "/"))
    if not path.parts or path.is_absolute() or PureWindowsPath(value).drive or ".." in path.parts:
        raise ValueError(f"expected a project-relative path: {value}")
    return str(path) + ("/" if value.endswith(("/", "\\")) else "")


def strings(data, key):
    values = data.get(key, [])
    if not isinstance(values, list) or any(
        not isinstance(s, str) or not s.strip() or s != s.strip() or not s.isprintable() for s in values
    ):
        raise ValueError(f"{key} must be a list of nonempty strings")
    return values


@dataclass
class Document:
    path: Path
    kind: str
    title: str
    status: Optional[str]
    tags: list[str]
    paths: list[str]
    replacement: str
    supersedes: list[str]
    source: str
    body: str


def parse_metadata(header, kind):
    data = yaml.load(header, Loader=MetadataLoader)
    if not isinstance(data, dict):
        raise TypeError("expected YAML metadata")
    if kind != "architecture" or "date" in data:
        stamp = str(data.get("date"))
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", stamp):
            raise ValueError("date must be YYYY-MM-DD")
        date.fromisoformat(stamp)
    tags = strings(data, "tags")
    if not tags:
        raise ValueError("tags must contain at least one term")
    paths = [relative_path(p) for p in strings(data, "paths")]
    if kind == "architecture":
        for key in ("status", "supersedes", "superseded_by"):
            if key in data:
                raise ValueError(f"architecture pages cannot have {key}")
        return None, tags, paths, "", [], ""

    statuses = STATUSES if kind == "reference" else COMMON_STATUSES
    if data.get("status") not in statuses:
        raise ValueError(f"status must be one of {', '.join(statuses)}")
    source = ""
    if kind == "reference":
        source = data.get("source")
        if not isinstance(source, str) or not source.strip() or not source.isprintable():
            raise ValueError("source must be a nonempty title or URL")
    previous = strings(data, "supersedes")
    replacement = data.get("superseded_by", "")
    if (data["status"] == "superseded") != ("superseded_by" in data):
        raise ValueError("only superseded documents must have superseded_by")
    if previous and data["status"] == "proposed":
        raise ValueError("a proposal cannot supersede another document")
    for name in previous + ([replacement] if "superseded_by" in data else []):
        if not isinstance(name, str) or not re.fullmatch(r"[\w-]+\.md", name):
            raise ValueError("replacement links must be Markdown filenames in the same directory")
    return data["status"], tags, paths, replacement, previous, source


def catalog():
    for path in sorted(ARCHITECTURE.rglob("*.md")):
        yield "architecture", path
    for kind, folder in (("adr", "docs/decisions"), ("spec", "docs/specs")):
        for path in sorted(Path(folder).glob("*.md")):
            yield kind, path
    for path in sorted(DESIGN.rglob("*.md")):
        folders = path.relative_to(DESIGN).parts[:-1]
        if "media" in folders:
            continue
        if "references" in folders:
            yield "reference", path
        elif folders and folders[0] == "decisions":
            yield "ddr", path
        else:
            yield "guide", path


def read_document(path, kind, full):
    with path.open(encoding="utf-8-sig") as stream:
        if stream.readline().rstrip() != "---":
            if kind == "guide" or (kind == "architecture" and path.name == "README.md"):
                return None
            raise ValueError("missing YAML front matter")
        lines = []
        for line in stream:
            if line.rstrip() == "---":
                break
            lines.append(line)
        else:
            raise ValueError("unclosed YAML front matter")
        fields = parse_metadata("".join(lines), kind)
        title = next((line.strip() for line in stream if line.strip()), "")
        if not title.startswith("# "):
            raise ValueError("expected a # title after front matter")
        return Document(path, kind, title[2:].strip(), *fields, stream.read() if full else "")


def in_area(doc, area):
    return doc.path.is_relative_to(DESIGN / area) or area.casefold() in {t.casefold() for t in doc.tags}


def matches(doc, args):
    reasons = []
    for scope in doc.paths:
        if any(p == scope.rstrip("/") or (scope.endswith("/") and p.startswith(scope)) for p in args.path):
            reasons.append("path=" + scope)
    for tag in doc.tags:
        if tag.casefold() in args.tags:
            reasons.append("tag=" + tag)
    if args.query:
        text = "\n".join([doc.path.stem, doc.title, *doc.tags, doc.source, doc.body])
        if args.query.casefold() in text.casefold():
            reasons.append("text")
    return reasons


def search(docs, args):
    results = []
    for doc in docs.values():
        if args.status:
            if doc.status != args.status:
                continue
        elif doc.kind == "reference" and doc.status in ("superseded", "retired"):
            continue
        shared = args.area and doc.path == DIRECTION and doc.status == "accepted"
        if args.area and not shared and not in_area(doc, args.area):
            continue
        reasons = matches(doc, args)
        if shared:
            reasons.append("shared direction")
        elif not reasons and (args.path or args.tags or args.query):
            continue
        label = f"{doc.path.as_posix()} [{doc.status or doc.kind}] {doc.title}"
        if doc.replacement:
            label += f" -> {doc.replacement}"
        if reasons:
            label += " (" + ", ".join(reasons) + ")"
        by_path = any(reason.startswith("path=") for reason in reasons)
        rank = STATUSES.index(doc.status) if doc.status else 0
        results.append((not shared, rank, not by_path, -len(reasons), label))
    for *_, label in sorted(results)[:args.limit]:
        print(label)
    if len(results) > args.limit:
        print(f"{len(results) - args.limit} more matches. Narrow the search or raise --limit.")


def local_links(markdown, body):
    for token in markdown.parse(body):
        for child in token.children or []:
            if child.type not in ("link_open", "image"):
                continue
            url = urlsplit(child.attrGet("href" if child.type == "link_open" else "src"))
            if not url.scheme and not url.netloc and url.path:
                yield unquote(url.path)


def validate(docs, pages, errors):
    markdown = MarkdownIt("commonmark")
    graph = TopologicalSorter()
    # Windows may expose a short (8.3) path for the working directory.
    root = Path.cwd().resolve()

    @lru_cache(maxsize=256)
    def names(directory):
        return {entry.name for entry in directory.iterdir()}

    def resolve_exact(relative):
        target = (root / relative).resolve(strict=True).relative_to(root)
        # A case-insensitive checkout can resolve links that break on Linux.
        directory = root
        for part in relative.parts:
            if part == "..":
                directory = directory.parent
            else:
                if part not in names(directory):
                    raise ValueError("path spelling does not match the checkout")
                directory /= part
        return target

    def check_links(path, body, *, warn_history=False):
        for link in local_links(markdown, body):
            try:
                target = resolve_exact(path.parent / link)
            except (ValueError, OSError, RuntimeError):
                errors.append(f"{path.as_posix()}: invalid local link: {link}")
                continue
            record = docs.get(target)
            if warn_history and record and record.status in ("retired", "superseded"):
                hint = f" -> {record.replacement}" if record.replacement else ""
                print(f"warning: {path.as_posix()}: {record.status} {record.kind}: {link}{hint}", file=sys.stderr)

    for page in pages:
        try:
            check_links(page, page.read_text(encoding="utf-8-sig"), warn_history=True)
        except (OSError, ValueError) as exc:
            errors.append(f"{page.as_posix()}: {exc}")

    for path, doc in docs.items():
        for scope in doc.paths:
            try:
                target = resolve_exact(Path(scope))
                valid = target.is_dir() if scope.endswith("/") else target.is_file()
            except (ValueError, OSError, RuntimeError):
                valid = False
            if not valid:
                print(f"warning: {path.as_posix()}: check path, case and kind: {scope}", file=sys.stderr)
        current = doc.kind == "architecture" or (doc.kind == "guide" and doc.status == "accepted")
        check_links(path, f"# {doc.title}\n{doc.body}", warn_history=current)
        if doc.replacement:
            successor = path.with_name(doc.replacement)
            graph.add(path, successor)
            if successor not in docs or path.name not in docs[successor].supersedes:
                errors.append(f"{path.as_posix()}: {doc.replacement} must exist and list this file in supersedes")
        for name in doc.supersedes:
            predecessor = path.with_name(name)
            if predecessor not in docs or docs[predecessor].replacement != path.name:
                errors.append(f"{path.as_posix()}: {name} must exist and point back with superseded_by")
    try:
        graph.prepare()
    except CycleError as exc:
        errors.append("replacement cycle: " + " -> ".join(p.as_posix() for p in exc.args[1]))
    if not errors:
        print(f"Validated {len(docs)} document{'' if len(docs) == 1 else 's'}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    find = commands.add_parser("search", help="list documents matching any tag, affected path or text")
    find.add_argument("--tags", default="", help="comma-separated exact tags")
    find.add_argument("--path", action="append", default=[], type=relative_path,
                      help="project-relative file path (repeatable)")
    find.add_argument("--query", help="case-insensitive substring in name, title, tags, source or body")
    find.add_argument("--area", type=relative_path,
                      help="design subtree or area tag, with accepted shared art direction")
    find.add_argument("--type", choices=KINDS)
    find.add_argument("--status", choices=STATUSES,
                      help="include only this status (excludes architecture pages)")
    find.add_argument("--limit", type=int, default=10)
    commands.add_parser("validate", help="check metadata, links and replacement chains")
    args = parser.parse_args()
    checking = args.command == "validate"
    if not checking:
        if args.area:
            args.area = args.area.rstrip("/")
        if args.limit < 1:
            parser.error("--limit must be positive")
        args.tags = {s.strip().casefold() for s in args.tags.split(",") if s.strip()}

    docs, numbers, pages, errors = {}, {}, [], []
    for kind, path in catalog():
        if not checking and args.type and args.type != kind:
            continue
        name = path.as_posix()
        try:
            doc = read_document(path, kind, checking or bool(args.query))
        except (OSError, TypeError, ValueError, yaml.YAMLError) as exc:
            errors.append(f"{name}: {exc}")
            continue
        if doc is None:
            pages.append(path)
            continue
        docs[path] = doc
        if not re.fullmatch(r"[\w-]+\.md", path.name):
            errors.append(f"{name}: use letters, digits, underscores or hyphens in filenames")
        if kind in ("adr", "ddr"):
            number, _, slug = path.stem.partition("-")
            key = kind, number
            if not re.fullmatch("[0-9]{4}", number) or number == "0000" or not slug:
                errors.append(f"{name}: expected NNNN-<title>.md starting at 0001")
            elif key in numbers:
                errors.append(f"{name}: duplicate {kind.upper()} number {number} with {numbers[key]}")
            numbers[key] = name
    if checking:
        overview = Path("ARCHITECTURE.md")
        if ARCHITECTURE.is_dir() and overview.is_file():
            pages.append(overview)
        validate(docs, pages, errors)
    else:
        search(docs, args)
    for error in errors:
        print("error:", error, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    for output in (sys.stdout, sys.stderr):
        output.reconfigure(encoding="utf-8")
    sys.exit(main())
