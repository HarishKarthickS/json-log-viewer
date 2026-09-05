from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from json_log_viewer.domain.level import parse_priority
from json_log_viewer.domain.record import LogRecord

_TS_KEYS = ("timestamp", "ts", "@timestamp", "time", "datetime", "_SOURCE_REALTIME_TIMESTAMP")
_PRI_KEYS = ("priority", "pri", "level", "lvl", "severity", "SYSLOG_PRIORITY")
_MSG_KEYS = ("message", "msg", "MESSAGE", "text", "event")
_UNIT_KEYS = ("unit", "logger", "service", "SYSLOG_IDENTIFIER", "ident", "name", "logger_name")


def parse_line(raw: str, line_no: int) -> LogRecord:
    text = raw.strip()
    if not text:
        return LogRecord.broken(raw, "empty line", line_no)
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        return LogRecord.broken(raw, f"invalid JSON ({exc.msg})", line_no)
    if not isinstance(payload, dict):
        return LogRecord.broken(raw, "JSON root is not an object", line_no)
    return _from_object(payload, raw)


def _from_object(payload: dict[str, Any], raw: str) -> LogRecord:
    ts = _take_timestamp(payload)
    pri = parse_priority(_first(payload, _PRI_KEYS) or "info")
    unit = str(_first(payload, _UNIT_KEYS) or "-")
    message = str(_first(payload, _MSG_KEYS) or "")
    fields: dict[str, str] = {}
    for key, value in payload.items():
        if isinstance(value, (dict, list)):
            fields[key.lower()] = json.dumps(value, separators=(",", ":"))
        else:
            fields[key.lower()] = str(value)
    return LogRecord(
        timestamp=ts,
        priority=pri,
        unit=unit[:48],
        message=message.replace("\n", " ").strip(),
        fields=fields,
        raw=raw.rstrip("\n"),
    )


def _first(payload: dict[str, Any], keys: tuple[str, ...]) -> Any:
    lower = {str(k).lower(): v for k, v in payload.items()}
    for key in keys:
        if key.lower() in lower:
            return lower[key.lower()]
    return None


def _take_timestamp(payload: dict[str, Any]) -> datetime:
    raw = _first(payload, _TS_KEYS)
    if raw is None:
        return datetime.now(timezone.utc)
    if isinstance(raw, (int, float)):
        value = float(raw)
        if value > 1e12:
            value /= 1000.0
        return datetime.fromtimestamp(value, tz=timezone.utc)
    text = str(raw).strip()
    if text.isdigit():
        return _take_timestamp({"timestamp": int(text)})
    iso = text.replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(iso)
    except ValueError:
        return datetime.now(timezone.utc)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed
