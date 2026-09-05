from __future__ import annotations

from enum import IntEnum


class Priority(IntEnum):
    """syslog / journald priority (0 = most severe)."""

    EMERG = 0
    ALERT = 1
    CRIT = 2
    ERR = 3
    WARNING = 4
    NOTICE = 5
    INFO = 6
    DEBUG = 7

    @property
    def short(self) -> str:
        return {
            Priority.EMERG: "emerg",
            Priority.ALERT: "alert",
            Priority.CRIT: "crit",
            Priority.ERR: "err",
            Priority.WARNING: "warning",
            Priority.NOTICE: "notice",
            Priority.INFO: "info",
            Priority.DEBUG: "debug",
        }[self]

    @property
    def column(self) -> str:
        return f"{int(self):<2} {self.short}"


_ALIASES: dict[str, Priority] = {
    "0": Priority.EMERG,
    "emerg": Priority.EMERG,
    "emergency": Priority.EMERG,
    "panic": Priority.EMERG,
    "1": Priority.ALERT,
    "alert": Priority.ALERT,
    "2": Priority.CRIT,
    "crit": Priority.CRIT,
    "critical": Priority.CRIT,
    "fatal": Priority.CRIT,
    "3": Priority.ERR,
    "err": Priority.ERR,
    "error": Priority.ERR,
    "4": Priority.WARNING,
    "warn": Priority.WARNING,
    "warning": Priority.WARNING,
    "5": Priority.NOTICE,
    "notice": Priority.NOTICE,
    "6": Priority.INFO,
    "info": Priority.INFO,
    "information": Priority.INFO,
    "7": Priority.DEBUG,
    "debug": Priority.DEBUG,
    "trace": Priority.DEBUG,
    "verbose": Priority.DEBUG,
}


def parse_priority(value: object) -> Priority:
    if isinstance(value, bool):
        return Priority.INFO
    if isinstance(value, int):
        if 0 <= value <= 7:
            return Priority(value)
        return Priority.INFO
    if isinstance(value, float):
        return parse_priority(int(value))
    text = str(value).strip().lower()
    return _ALIASES.get(text, Priority.INFO)
