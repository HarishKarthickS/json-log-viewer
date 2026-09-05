from __future__ import annotations

from dataclasses import dataclass

from json_log_viewer.domain.level import Priority, parse_priority
from json_log_viewer.domain.record import LogRecord


@dataclass(frozen=True, slots=True)
class FilterSpec:
    """journalctl-like: --priority and FIELD=value plus message needle."""

    min_priority: Priority | None = None
    field_name: str | None = None
    field_value: str | None = None
    needle: str = ""

    def matches(self, record: LogRecord) -> bool:
        if self.min_priority is not None and record.priority > self.min_priority:
            return False
        if self.field_name and self.field_value is not None:
            actual = record.field_value(self.field_name)
            if actual is None or actual.lower() != self.field_value.lower():
                return False
        if self.needle:
            hay = f"{record.unit} {record.message} {record.raw}".lower()
            if self.needle.lower() not in hay:
                return False
        return True

    def status_bits(self) -> list[str]:
        bits: list[str] = []
        if self.min_priority is not None:
            bits.append(f"pri<={self.min_priority.short}")
        if self.field_name and self.field_value is not None:
            bits.append(f"{self.field_name}={self.field_value}")
        if self.needle:
            bits.append(f'"{self.needle}"')
        return bits or ["unfiltered"]


def parse_field_expr(expr: str) -> tuple[str, str]:
    if "=" not in expr:
        raise ValueError("field filter must look like name=value")
    name, value = expr.split("=", 1)
    name, value = name.strip(), value.strip()
    if not name or not value:
        raise ValueError("field filter must look like name=value")
    return name, value


def priority_from_cli(text: str | None) -> Priority | None:
    if text is None or text.strip() == "":
        return None
    return parse_priority(text)
