from __future__ import annotations

import sqlite3
import tempfile
import unittest
from pathlib import Path

from stacknotes import NoteStore


class NoteStoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.db = Path(self._tmp.name) / "notes.db"
        self.store = NoteStore(self.db)
        self.addCleanup(self.store.close)

    def test_add_and_list_round_trip(self) -> None:
        first = self.store.add("First note")
        second = self.store.add("Second note")

        notes = self.store.all()
        self.assertEqual([note.id for note in notes], [first.id, second.id])
        self.assertEqual([note.text for note in notes], ["First note", "Second note"])
        self.assertTrue(first.created_at)

    def test_tags_are_normalized_and_deduplicated(self) -> None:
        note = self.store.add("Tagged", [" Work ", "work", "URGENT"])

        self.assertEqual(note.tags, ("work", "urgent"))
        self.assertEqual(self.store.all()[0].tags, ("work", "urgent"))

    def test_list_filters_by_tag(self) -> None:
        self.store.add("Work item", ["work"])
        self.store.add("Home item", ["home"])
        self.store.add("Both", ["work", "home"])

        self.assertEqual(
            [note.text for note in self.store.all("work")],
            ["Work item", "Both"],
        )
        self.assertEqual(self.store.all("missing"), [])

    def test_search_is_case_insensitive(self) -> None:
        self.store.add("Review the stack map")
        self.store.add("Something else")

        self.assertEqual(
            [note.text for note in self.store.search("STACK")],
            ["Review the stack map"],
        )

    def test_notes_persist_across_connections(self) -> None:
        self.store.add("Survives a restart")
        self.store.close()

        reopened = NoteStore(self.db)
        self.addCleanup(reopened.close)

        self.assertEqual(
            [note.text for note in reopened.all()],
            ["Survives a restart"],
        )

    def test_migrates_database_from_previous_layer(self) -> None:
        legacy_db = Path(self._tmp.name) / "legacy.db"
        connection = sqlite3.connect(legacy_db)
        connection.execute(
            """
            CREATE TABLE notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL
            )
            """
        )
        connection.execute("INSERT INTO notes (text) VALUES ('Legacy note')")
        connection.commit()
        connection.close()

        migrated = NoteStore(legacy_db)
        self.addCleanup(migrated.close)

        note = migrated.all()[0]
        self.assertEqual(note.text, "Legacy note")
        self.assertEqual(note.tags, ())

        migrated.add("New note", ["new"])
        self.assertEqual([n.text for n in migrated.all("new")], ["New note"])


if __name__ == "__main__":
    unittest.main()
