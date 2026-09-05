from __future__ import annotations

from json_log_viewer.domain.filters import FilterSpec
from json_log_viewer.domain.level import Priority
from json_log_viewer.domain.record import LogRecord
from json_log_viewer.ui.theme import PRIORITY_COLOR

COL_TIME = 16
COL_PRI = 11
COL_UNIT = 16
COL_MSG = 72

SEP = "  "


def clip(text: str, width: int) -> str:
    if width <= 0:
        return ""
    if len(text) <= width:
        return text.ljust(width)
    if width <= 3:
        return text[:width]
    return text[: width - 2] + ".."


def format_row(record: LogRecord, msg_width: int = COL_MSG) -> str:
    return SEP.join(
        [
            clip(record.time_column, COL_TIME),
            clip(record.priority.column, COL_PRI),
            clip(record.unit, COL_UNIT),
            clip(record.message, msg_width),
        ]
    )


def header_line(msg_width: int = COL_MSG) -> str:
    return SEP.join(
        [
            clip("TIME", COL_TIME),
            clip("PRI", COL_PRI),
            clip("UNIT", COL_UNIT),
            clip("MESSAGE", msg_width),
        ]
    )


def ansi_row(record: LogRecord, msg_width: int = COL_MSG) -> str:
    hex_color = PRIORITY_COLOR[record.priority]
    r, g, b = _hex_rgb(hex_color)
    time_part = clip(record.time_column, COL_TIME)
    pri_part = clip(record.priority.column, COL_PRI)
    unit_part = clip(record.unit, COL_UNIT)
    msg_part = clip(record.message, msg_width)
    gray = _hex_rgb("#8c8c8c")
    white = _hex_rgb("#e6e6e6")
    return (
        _fg(*gray)
        + time_part
        + _reset()
        + SEP
        + _fg(r, g, b)
        + pri_part
        + _reset()
        + SEP
        + _fg(*white)
        + unit_part
        + SEP
        + msg_part
        + _reset()
    )


def dump_table(
    records: list[LogRecord],
    spec: FilterSpec,
    *,
    path: str,
    follow: bool,
    error: str | None = None,
    empty_hint: str = "-- No entries --",
) -> str:
    bits = ["json-log-viewer", path, "follow:" + ("on" if follow else "off")]
    bits.extend(spec.status_bits())
    mast = " " + "  ".join(bits)
    lines = [mast, header_line()]
    if error:
        lines.append("")
        lines.append(error)
        return "\n".join(lines) + "\n"
    visible = [row for row in records if spec.matches(row)]
    if not visible:
        lines.append(empty_hint)
        return "\n".join(lines) + "\n"
    for record in visible:
        lines.append(format_row(record))
    lines.append(f"-- {len(visible)} entries  q quit  / needle  p pri  f field  space follow --")
    return "\n".join(lines) + "\n"


def _hex_rgb(color: str) -> tuple[int, int, int]:
    h = color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _fg(r: int, g: int, b: int) -> str:
    return f"\x1b[38;2;{r};{g};{b}m"


def _reset() -> str:
    return "\x1b[0m"


def severity_legend() -> str:
    names = [
        (Priority.DEBUG, "debug=gray"),
        (Priority.INFO, "info=white"),
        (Priority.WARNING, "warning=yellow"),
        (Priority.ERR, "err=red"),
    ]
    return " ".join(label for _, label in names)
