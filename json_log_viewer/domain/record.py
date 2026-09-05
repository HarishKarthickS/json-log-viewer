from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from json_log_viewer.domain.level import Priority


@dataclass(frozen=True, slots=True)
class LogRecord:
    timestamp: datetime
    priority: Priority
    unit: str
    message: str
    fields: dict[str, str] = field(default_factory=dict)
    raw: str = ""
    parse_error: str | None = None

    @property
    def time_column(self) -> str:
        local = self.timestamp.astimezone()
        return local.strftime("%b %d %H:%M:%S")

    def field_value(self, name: str) -> str | None:
        key = name.strip().lower()
        if key in self.fields:
            return self.fields[key]
        builtins = {
            "unit": self.unit,
            "logger": self.unit,
            "service": self.fields.get("service", self.unit),
            "message": self.message,
            "msg": self.message,
            "priority": self.priority.short,
            "level": self.priority.short,
            "pri": str(int(self.priority)),
        }
        return builtins.get(key)

    @classmethod
    def broken(cls, raw: str, reason: str, line_no: int) -> LogRecord:
        return cls(
            timestamp=datetime.now(timezone.utc),
            priority=Priority.ERR,
            unit="parser",
            message=f"line {line_no}: {reason}",
            fields={"line": str(line_no)},
            raw=raw,
            parse_error=reason,
        )
