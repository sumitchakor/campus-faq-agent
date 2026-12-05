"""Loads the department documents from the docs/ folder.

Each document is a Markdown file with a small header:

    ---
    title: Fee structure 2026-27
    source: https://...
    retrieved: 2026-12-05
    ---

    ## Section heading
    - One fact per line.

Every "## " section becomes one passage. Every bullet line inside it is a
candidate answer line, so answers are always copied word for word from a
document and never invented.
"""

import os
from dataclasses import dataclass, field
from typing import List

from .text import tokens

DEFAULT_DOCS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")


@dataclass
class Passage:
    doc_title: str
    section: str
    source: str
    retrieved: str
    lines: List[str]
    file: str
    tokens: List[str] = field(default_factory=list)
    line_tokens: List[List[str]] = field(default_factory=list)

    @property
    def text(self):
        return "\n".join(self.lines)


def _parse_header(raw, path):
    if not raw.startswith("---"):
        raise ValueError(f"{path}: missing '---' header block")
    end = raw.find("\n---", 3)
    if end == -1:
        raise ValueError(f"{path}: header block is not closed with '---'")
    meta = {}
    for line in raw[3:end].strip().splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip().lower()] = value.strip()
    for key in ("title", "source", "retrieved"):
        if not meta.get(key):
            raise ValueError(f"{path}: header is missing '{key}'")
    body = raw[end + 4:]
    return meta, body


def load_passages(docs_dir=DEFAULT_DOCS_DIR):
    files = sorted(f for f in os.listdir(docs_dir) if f.endswith(".md"))
    if not files:
        raise ValueError(f"No .md documents found in {docs_dir}")
    passages = []
    for name in files:
        path = os.path.join(docs_dir, name)
        with open(path, encoding="utf-8") as fh:
            meta, body = _parse_header(fh.read(), path)
        section, lines = None, []

        def flush():
            if section and lines:
                passages.append(Passage(meta["title"], section, meta["source"], meta["retrieved"], list(lines), name))

        for line in body.splitlines():
            line = line.strip()
            if line.startswith("## "):
                flush()
                section, lines = line[3:].strip(), []
            elif line.startswith("- ") and section:
                lines.append(line[2:].strip())
            elif line and section:
                lines.append(line)
        flush()

    for p in passages:
        # Title and section heading are part of what a passage is "about".
        header = tokens(p.doc_title + " " + p.section)
        p.line_tokens = [tokens(l) for l in p.lines]
        p.tokens = header + [t for lt in p.line_tokens for t in lt]
    return passages
