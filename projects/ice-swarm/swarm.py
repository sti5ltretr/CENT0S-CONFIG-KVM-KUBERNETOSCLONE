#!/usr/bin/env python3
"""Local ice swarm index. Answers only from node files in this folder."""

from __future__ import annotations

import sys
from pathlib import Path

NODES = Path(__file__).resolve().parent / "nodes"


def load_nodes() -> dict[str, str]:
    nodes = {}
    for path in sorted(NODES.glob("*.md")):
        nodes[path.stem] = path.read_text(encoding="utf-8")
    return nodes


def main(argv: list[str]) -> int:
    nodes = load_nodes()
    if not argv or argv[0] in {"help", "-h"}:
        print("nodes: " + ", ".join(nodes))
        print("usage: swarm.py list | show NAME | ask WORDS")
        return 0
    command = argv[0]
    if command == "list":
        for name in nodes:
            print(name)
        return 0
    if command == "show" and len(argv) == 2:
        text = nodes.get(argv[1])
        if text is None:
            print(f"unknown node: {argv[1]}", file=sys.stderr)
            return 1
        print(text)
        return 0
    if command == "ask" and len(argv) >= 2:
        words = [word.lower() for word in " ".join(argv[1:]).split() if word]
        hits = []
        for name, text in nodes.items():
            lowered = text.lower()
            score = sum(lowered.count(word) for word in words)
            if score:
                hits.append((score, name, text))
        if not hits:
            print("no node matched")
            return 0
        for score, name, text in sorted(hits, reverse=True):
            print(f"## {name} ({score})")
            print(text.strip())
            print()
        return 0
    print("usage: swarm.py list | show NAME | ask WORDS", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
