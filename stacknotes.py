#!/usr/bin/env python3
"""Stack Notes: a deliberately small notes CLI for the stacked PR demo.

This first layer keeps every note in memory. Later layers add SQLite
persistence, tags, search, and tests.
"""

from __future__ import annotations

import argparse


NOTES: list[dict[str, object]] = []


def add_note(text: str) -> dict[str, object]:
    """Append a note and return it."""
    note: dict[str, object] = {"id": len(NOTES) + 1, "text": text}
    NOTES.append(note)
    return note


def list_notes() -> list[dict[str, object]]:
    """Return all notes in insertion order."""
    return list(NOTES)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="stacknotes",
        description="A tiny note-taking CLI used to demonstrate stacked pull requests.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="add a note")
    add_parser.add_argument("text", help="note text")

    subparsers.add_parser("list", help="list every note")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "add":
        note = add_note(args.text)
        print(f"Added note #{note['id']}")
    elif args.command == "list":
        notes = list_notes()
        if not notes:
            print('No notes yet. Add one with: stacknotes add "your note"')
        for note in notes:
            print(f"{note['id']:>3}  {note['text']}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
