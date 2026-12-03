#!/usr/bin/env python3
"""Stack Notes: a tiny notes CLI for the stacked PR demo.

Notes now live in SQLite instead of memory. Layer 3 adds tags and search;
layer 4 adds tests and CI.
"""

from __future__ import annotations

import argparse
import sqlite3
from dataclasses import dataclass
from pathlib import Path


DEFAULT_DB = Path("notes.db")


@dataclass(frozen=True)
class Note:
    id: int
    text: str


class NoteStore:
    """A small SQLite-backed note store."""

    def __init__(self, path: str | Path = DEFAULT_DB) -> None:
        self.path = Path(path)
        self._connection = sqlite3.connect(self.path)
        self._connection.row_factory = sqlite3.Row
        self._create_schema()

    def _create_schema(self) -> None:
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL
            )
            """
        )
        self._connection.commit()

    def add(self, text: str) -> Note:
        cursor = self._connection.execute(
            "INSERT INTO notes (text) VALUES (?)",
            (text,),
        )
        self._connection.commit()
        return Note(id=int(cursor.lastrowid), text=text)

    def all(self) -> list[Note]:
        rows = self._connection.execute(
            "SELECT id, text FROM notes ORDER BY id"
        ).fetchall()
        return [Note(id=row["id"], text=row["text"]) for row in rows]

    def close(self) -> None:
        self._connection.close()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="stacknotes",
        description="A tiny note-taking CLI used to demonstrate stacked pull requests.",
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB,
        help="SQLite database path (default: notes.db)",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="add a note")
    add_parser.add_argument("text", help="note text")

    subparsers.add_parser("list", help="list every note")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    store = NoteStore(args.db)

    try:
        if args.command == "add":
            note = store.add(args.text)
            print(f"Added note #{note.id}")
        elif args.command == "list":
            notes = store.all()
            if not notes:
                print('No notes yet. Add one with: stacknotes add "your note"')
            for note in notes:
                print(f"{note.id:>3}  {note.text}")
    finally:
        store.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
