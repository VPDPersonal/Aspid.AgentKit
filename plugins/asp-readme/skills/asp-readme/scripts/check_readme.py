#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown-it-py==3.0.0"]
# ///
"""Check local Markdown and HTML paths without network requests."""

import argparse
from collections import Counter
from functools import lru_cache
from html.parser import HTMLParser
import os
from pathlib import Path
import sys
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt


def srcset_urls(value):
    position = 0
    while position < len(value):
        while position < len(value) and (value[position].isspace() or value[position] == ","):
            position += 1
        start = position
        while position < len(value) and not value[position].isspace():
            position += 1
        url = value[start:position]
        if not url:
            break
        yield url.rstrip(",")
        if url.endswith(","):
            continue
        depth = 0
        while position < len(value):
            character = value[position]
            position += 1
            if character == "(":
                depth += 1
            elif character == ")":
                depth = max(0, depth - 1)
            elif character == "," and depth == 0:
                break


class HTMLDestinations(HTMLParser):
    def __init__(self, first_line):
        super().__init__(convert_charrefs=True)
        self.first_line = first_line
        self.destinations = []

    def handle_starttag(self, tag, attributes):
        line = self.first_line + self.getpos()[0] - 1
        for name, value in attributes:
            if value is None:
                continue
            if name in {"href", "src", "poster"}:
                self.destinations.append((line, value))
            elif name == "srcset":
                self.destinations.extend((line, url) for url in srcset_urls(value))


def html_destinations(content, first_line):
    parser = HTMLDestinations(first_line)
    parser.feed(content)
    parser.close()
    return parser.destinations


def destinations(content):
    for token in MarkdownIt("commonmark", {"html": True}).parse(content):
        line = token.map[0] + 1 if token.map else 1
        if token.type == "html_block":
            yield from html_destinations(token.content, line)
        elif token.type == "inline":
            for child in token.children or []:
                if child.type in {"softbreak", "hardbreak"}:
                    line += 1
                elif child.type == "link_open":
                    yield line, child.attrGet("href")
                elif child.type == "image":
                    yield line, child.attrGet("src")
                elif child.type == "html_inline":
                    yield from html_destinations(child.content, line)


@lru_cache(maxsize=None)
def directory_names(directory):
    return {entry.name for entry in directory.iterdir()}


def path_error(candidate, root):
    candidate = Path(os.path.abspath(candidate))
    try:
        relative = candidate.relative_to(root)
        candidate.resolve().relative_to(root)
    except ValueError:
        return "путь находится вне --root"
    except (OSError, RuntimeError) as error:
        return str(error)
    current = root
    try:
        for part in relative.parts:
            if part not in directory_names(current):
                return "путь отсутствует или не совпадает регистр имени"
            current /= part
        if not candidate.exists():
            return "путь отсутствует"
    except OSError as error:
        return str(error)
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="Корневой каталог репозитория или пакета")
    parser.add_argument("readmes", nargs="+", type=Path, help="Пути относительно --root или абсолютные пути")
    arguments = parser.parse_args()
    root = arguments.root.resolve()
    if not root.is_dir():
        parser.error("--root должен указывать на существующий каталог")

    counts = Counter()
    for argument in dict.fromkeys(arguments.readmes):
        document = argument if argument.is_absolute() else root / argument
        error = path_error(document, root)
        if error:
            print(f"{argument}: {error}", file=sys.stderr)
            counts["errors"] += 1
            continue
        document = document.resolve()
        try:
            content = document.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as error:
            print(f"{argument}: {error}", file=sys.stderr)
            counts["errors"] += 1
            continue
        for line, destination in destinations(content):
            location = f"{document.relative_to(root)}:{line}"
            try:
                url = urlsplit(destination)
            except ValueError as error:
                print(f"{location}: некорректный URL {destination!r}: {error}", file=sys.stderr)
                counts["errors"] += 1
                continue
            if url.scheme or url.netloc:
                counts["external"] += 1
                continue
            if not url.path:
                counts["fragment-only"] += 1
                continue
            if url.path.startswith("/"):
                print(f"{location}: SKIP — ссылка от корня сайта {destination!r}")
                counts["root-relative"] += 1
                continue
            counts["checked"] += 1
            error = path_error(document.parent / unquote(url.path), root)
            if error:
                print(f"{location}: {error}: {destination!r}", file=sys.stderr)
                counts["errors"] += 1

    print(f"Локальные пути: проверено {counts['checked']}, ошибок {counts['errors']}.")
    skipped = ", ".join(
        f"{kind}={counts[kind]}" for kind in ("external", "fragment-only", "root-relative")
    )
    print(f"Пропущенные ссылки: {skipped}. Цели якорных ссылок не проверяются.")
    return 1 if counts["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
