from __future__ import annotations

import unittest
from pathlib import Path

from json_log_viewer.data.parser import parse_line
from json_log_viewer.data.seed import default_sample_path
from json_log_viewer.data.source import read_all
from json_log_viewer.domain.filters import FilterSpec
from json_log_viewer.domain.level import Priority, parse_priority
from json_log_viewer.ui.table import dump_table


class DomainTests(unittest.TestCase):
    def test_priority_aliases(self) -> None:
        self.assertEqual(parse_priority("error"), Priority.ERR)
        self.assertEqual(parse_priority("WARN"), Priority.WARNING)
        self.assertEqual(parse_priority(2), Priority.CRIT)

    def test_filter_min_priority(self) -> None:
        rec = parse_line(
            '{"level":"info","message":"ok","unit":"api"}',
            1,
        )
        self.assertTrue(FilterSpec(min_priority=Priority.INFO).matches(rec))
        self.assertFalse(FilterSpec(min_priority=Priority.WARNING).matches(rec))

    def test_field_filter(self) -> None:
        rec = parse_line(
            '{"level":"err","message":"nope","service":"api","status":"404"}',
            1,
        )
        self.assertTrue(FilterSpec(field_name="service", field_value="api").matches(rec))
        self.assertFalse(FilterSpec(field_name="service", field_value="worker").matches(rec))


class IngestTests(unittest.TestCase):
    def test_broken_json(self) -> None:
        rec = parse_line("{nope", 9)
        self.assertIsNotNone(rec.parse_error)
        self.assertEqual(rec.priority, Priority.ERR)

    def test_sample_has_rows_and_errors(self) -> None:
        path = default_sample_path()
        rows = read_all(path)
        self.assertGreaterEqual(len(rows), 20)
        self.assertTrue(any(r.parse_error for r in rows))

    def test_dump_empty_and_table(self) -> None:
        path = Path("samples/journal.jsonl")
        rows = read_all(path)
        empty = dump_table(rows, FilterSpec(needle="no-such-token"), path=str(path), follow=False)
        self.assertIn("No matching lines.", empty)
        full = dump_table(rows, FilterSpec(), path=str(path), follow=True)
        self.assertIn("TIME", full)
        self.assertIn("LVL", full)
        self.assertIn("LOGGER", full)


if __name__ == "__main__":
    unittest.main()
