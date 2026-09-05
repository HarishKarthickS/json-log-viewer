from __future__ import annotations

from collections import Counter

from json_log_viewer.domain.filters import FilterSpec
from json_log_viewer.domain.level import Priority
from json_log_viewer.domain.record import LogRecord
from json_log_viewer.ui.theme import FG, PRIORITY_COLOR, TEAL

COL_TIME = 16
COL_LVL = 7
COL_LOGGER = 16
COL_MSG = 72

SEP = "  "

_LEVEL_ORDER = (
    Priority.EMERG,
    Priority.ALERT,
    Priority.CRIT,
    Priority.ERR,
    Priority.WARNING,
    Priority.NOTICE,
    Priority.INFO,
    Priority.DEBUG,
)


def clip(text: str, width: int) -> str:
    if width <= 0:
        return ""
    if len(text) <= width:
        return text.ljust(width)
    if width <= 3:
        return text[:width]
    return text[: width - 2] + ".."


def level_label(record: LogRecord) -> str:
    return record.priority.short


def format_row(record: LogRecord, msg_width: int = COL_MSG) -> str:
    return SEP.join(
        [
            clip(record.time_column, COL_TIME),
            clip(level_label(record), COL_LVL),
            clip(record.unit, COL_LOGGER),
            clip(record.message, msg_width),
        ]
    )


def header_line(msg_width: int = COL_MSG) -> str:
    return SEP.join(
        [
            clip("TIME", COL_TIME),
            clip("LVL", COL_LVL),
            clip("LOGGER", COL_LOGGER),
            clip("MESSAGE", msg_width),
        ]
    )


def ansi_row(record: LogRecord, msg_width: int = COL_MSG) -> str:
    hex_color = PRIORITY_COLOR[record.priority]
    r, g, b = _hex_rgb(hex_color)
    time_part = clip(record.time_column, COL_TIME)
    lvl_part = clip(level_label(record), COL_LVL)
    logger_part = clip(record.unit, COL_LOGGER)
    msg_part = clip(record.message, msg_width)
    teal = _hex_rgb(TEAL)
    white = _hex_rgb(FG)
    return (
        _fg(*teal)
        + time_part
        + _reset()
        + SEP
        + _fg(r, g, b)
        + lvl_part
        + _reset()
        + SEP
        + _fg(*white)
        + logger_part
        + SEP
        + msg_part
        + _reset()
    )


def histogram(records: list[LogRecord]) -> str:
    counts = Counter(row.priority for row in records)
    parts = [
        f"{pri.short}:{counts[pri]}"
        for pri in _LEVEL_ORDER
        if counts.get(pri)
    ]
    return " ".join(parts)


def dump_table(
    records: list[LogRecord],
    spec: FilterSpec,
    *,
    path: str,
    follow: bool,
    error: str | None = None,
    empty_hint: str = "No matching lines.",
) -> str:
    bits = ["jlv", path, "follow" if follow else "paused"]
    bits.extend(spec.status_bits())
    mast = " " + "  ".join(bits)
    lines = [mast, header_line()]
    if error:
        lines.append("")
        lines.append("Cannot read file.")
        lines.append(error)
        return "\n".join(lines) + "\n"
    visible = [row for row in records if spec.matches(row)]
    if not visible:
        lines.append(empty_hint)
        return "\n".join(lines) + "\n"
    for record in visible:
        lines.append(format_row(record))
    hist = histogram(visible)
    extra = f"  {hist}" if hist else ""
    lines.append(f"{len(visible)} lines{extra}  q quit  / search  p level  f field  space follow")
    return "\n".join(lines) + "\n"


def _hex_rgb(color: str) -> tuple[int, int, int]:
    h = color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _fg(r: int, g: int, b: int) -> str:
    return f"\x1b[38;2;{r};{g};{b}m"


def _reset() -> str:
    return "\x1b[0m"


def severity_legend() -> str:
    return "debug muted  info default  warning amber  err rose"
