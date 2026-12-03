#!/usr/bin/env python3
"""Stack Notes: a tiny notes CLI for the stacked PR demo.

Layer 3 adds tags, tag filtering, search, and an in-place schema migration
for databases created by the previous layer. Layer 4 adds tests and CI.
"""

from __future__ import annotations

import argparse
import sqlite3
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


DEFAULT_DB = Path("notes.db")


@dataclass(frozen=True)
class Note:
    id: int
    text: str
    tags: tuple[str, ...]
    created_at: str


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
                text TEXT NOT NULL,
                tags TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT ''
            )
            """
        )

        columns = {
            row["name"]
            for row in self._connection.execute("PRAGMA table_info(notes)").fetchall()
        }
        if "tags" not in columns:
            self._connection.execute(
                "ALTER TABLE notes ADD COLUMN tags TEXT NOT NULL DEFAULT ''"
            )
        if "created_at" not in columns:
            self._connection.execute(
                "ALTER TABLE notes ADD COLUMN created_at TEXT NOT NULL DEFAULT ''"
            )

        self._connection.commit()

    def add(self, text: str, tags: Iterable[str] = ()) -> Note:
        clean_tags = tuple(
            dict.fromkeys(tag.strip().lower() for tag in tags if tag.strip())
        )
        created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        cursor = self._connection.execute(
            "INSERT INTO notes (text, tags, created_at) VALUES (?, ?, ?)",
            (text, ",".join(clean_tags), created_at),
        )
        self._connection.commit()
        return Note(
            id=int(cursor.lastrowid),
            text=text,
            tags=clean_tags,
            created_at=created_at,
        )

    def all(self, tag: str | None = None) -> list[Note]:
        query = "SELECT id, text, tags, created_at FROM notes"
        params: tuple[str, ...] = ()
        if tag:
            query += " WHERE ',' || tags || ',' LIKE ?"
            params = (f"%,{tag.strip().lower()},%",)
        query += " ORDER BY id"

        rows = self._connection.execute(query, params).fetchall()
        return [self._row_to_note(row) for row in rows]

    def search(self, query: str) -> list[Note]:
        rows = self._connection.execute(
            """
            SELECT id, text, tags, created_at
            FROM notes
            WHERE LOWER(text) LIKE LOWER(?)
            ORDER BY id
            """,
            (f"%{query.strip()}%",),
        ).fetchall()
        return [self._row_to_note(row) for row in rows]

    def close(self) -> None:
        self._connection.close()

    @staticmethod
    def _row_to_note(row: sqlite3.Row) -> Note:
        raw_tags = row["tags"] or ""
        return Note(
            id=row["id"],
            text=row["text"],
            tags=tuple(tag for tag in raw_tags.split(",") if tag),
            created_at=row["created_at"],
        )


def format_note(note: Note) -> str:
    suffix = ""
    if note.tags:
        suffix = "  [" + " ".join(f"#{tag}" for tag in note.tags) + "]"
    return f"{note.id:>3}  {note.text}{suffix}"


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
    add_parser.add_argument(
        "--tag",
        dest="tags",
        action="append",
        default=[],
        metavar="TAG",
        help="attach a tag (repeatable)",
    )

    list_parser = subparsers.add_parser("list", help="list notes")
    list_parser.add_argument("--tag", metavar="TAG", help="only show this tag")

    search_parser = subparsers.add_parser("search", help="search note text")
    search_parser.add_argument("query", help="text to look for")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    store = NoteStore(args.db)

    try:
        if args.command == "add":
            note = store.add(args.text, args.tags)
            print(f"Added note #{note.id}")
        elif args.command == "list":
            notes = store.all(args.tag)
            if not notes:
                if args.tag:
                    print(f"No notes tagged #{args.tag}.")
                else:
                    print('No notes yet. Add one with: stacknotes add "your note"')
            for note in notes:
                print(format_note(note))
        elif args.command == "search":
            notes = store.search(args.query)
            if not notes:
                print(f'No notes match "{args.query}".')
            for note in notes:
                print(format_note(note))
    finally:
        store.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
