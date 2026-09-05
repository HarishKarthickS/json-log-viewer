from __future__ import annotations

from collections.abc import Iterable, Iterator
from pathlib import Path

from json_log_viewer.data.parser import parse_line
from json_log_viewer.domain.record import LogRecord


class SourceError(Exception):
    def __init__(self, path: Path, detail: str) -> None:
        super().__init__(f"Failed to open journal: {path}: {detail}")
        self.path = path
        self.detail = detail


def read_all(path: Path) -> list[LogRecord]:
    return list(iter_path(path))


def iter_path(path: Path) -> Iterator[LogRecord]:
    try:
        handle = path.open("r", encoding="utf-8", errors="replace")
    except OSError as exc:
        raise SourceError(path, exc.strerror or str(exc)) from exc
    with handle:
        for index, line in enumerate(handle, start=1):
            if line.strip():
                yield parse_line(line, index)


class FollowCursor:
    """Byte-offset tail, journalctl -f style."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self._offset = 0
        self._line_no = 0

    def catch_up(self) -> list[LogRecord]:
        return self.poll(from_start=True)

    def poll(self, from_start: bool = False) -> list[LogRecord]:
        try:
            stat = self.path.stat()
        except OSError as exc:
            raise SourceError(self.path, exc.strerror or str(exc)) from exc
        if from_start:
            self._offset = 0
            self._line_no = 0
        if stat.st_size < self._offset:
            self._offset = 0
            self._line_no = 0
        if stat.st_size == self._offset:
            return []
        try:
            handle = self.path.open("r", encoding="utf-8", errors="replace")
        except OSError as exc:
            raise SourceError(self.path, exc.strerror or str(exc)) from exc
        records: list[LogRecord] = []
        with handle:
            handle.seek(self._offset)
            while True:
                line = handle.readline()
                if not line:
                    break
                if not line.endswith("\n"):
                    break
                self._offset = handle.tell()
                self._line_no += 1
                if line.strip():
                    records.append(parse_line(line, self._line_no))
        return records


def flatten(batches: Iterable[Iterable[LogRecord]]) -> list[LogRecord]:
    out: list[LogRecord] = []
    for batch in batches:
        out.extend(batch)
    return out
