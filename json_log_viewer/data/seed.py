from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

SAMPLE_RELATIVE = Path("samples") / "journal.jsonl"


def default_sample_path() -> Path:
    here = Path(__file__).resolve().parents[2]
    return here / SAMPLE_RELATIVE


def seed_events() -> list[dict[str, object]]:
    origin = datetime(2026, 9, 5, 15, 18, 0, tzinfo=timezone.utc)
    rows: list[dict[str, object]] = []
    script = [
        (0, "info", "sshd", "Accepted publickey for harish from 10.0.0.12", {"pid": "4412"}),
        (1, "debug", "sshd", "starting session 2048", {"pid": "4412"}),
        (2, "info", "api.http", "GET /health 200 11ms", {"service": "api", "status": "200"}),
        (4, "info", "api.http", "POST /v1/orders 201 84ms", {"service": "api", "status": "201"}),
        (5, "notice", "api.auth", "session issued uid=42", {"service": "api", "uid": "42"}),
        (8, "warning", "api.auth", "token near expiry uid=42", {"service": "api", "uid": "42"}),
        (9, "info", "nginx", "10.0.0.9 - GET /assets/app.css 200", {"unit": "nginx"}),
        (11, "err", "api.db", "connection refused host=pg-1", {"service": "api", "host": "pg-1"}),
        (12, "warning", "api.db", "retry 1/3 host=pg-1", {"service": "api", "host": "pg-1"}),
        (14, "info", "api.db", "pool restored host=pg-1", {"service": "api", "host": "pg-1"}),
        (18, "debug", "worker", "job dequeue id=881", {"service": "worker", "job": "881"}),
        (19, "info", "worker", "job complete id=881 210ms", {"service": "worker", "job": "881"}),
        (22, "crit", "kernel", "Out of memory: Kill process 991 (node)", {"pid": "991"}),
        (23, "err", "systemd", "Failed to start docker.service", {"unit": "docker.service"}),
        (25, "warning", "disk", "ext4 warning: delayed allocation failure", {"device": "sda1"}),
        (28, "info", "cron", "CRON[1204]: (root) CMD (/usr/lib/sysstat/sa1)", {"pid": "1204"}),
        (31, "notice", "api.http", "rate-limit remaining=12 ip=10.0.0.9", {"service": "api"}),
        (33, "err", "api.http", "GET /v1/orders/missing 404 4ms", {"service": "api", "status": "404"}),
        (36, "info", "api.http", "GET /metrics 200 3ms", {"service": "api", "status": "200"}),
        (40, "debug", "worker", "heartbeat ok", {"service": "worker"}),
        (41, "warning", "sshd", "Failed password for invalid user guest from 203.0.113.8", {"pid": "5100"}),
        (42, "info", "sshd", "Disconnected from 203.0.113.8 port 44112", {"pid": "5100"}),
        (45, "info", "api.http", "DELETE /v1/sessions 204 9ms", {"service": "api", "status": "204"}),
        (48, "err", "parser-demo", "this line is valid JSON with an error level", {"service": "demo"}),
    ]
    for offset, level, unit, message, extra in script:
        row: dict[str, object] = {
            "timestamp": (origin + timedelta(seconds=offset)).isoformat().replace("+00:00", "Z"),
            "level": level,
            "unit": unit,
            "message": message,
        }
        row.update(extra)
        rows.append(row)
    return rows


def write_sample(path: Path | None = None) -> Path:
    target = path or default_sample_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8", newline="\n") as handle:
        for row in seed_events():
            handle.write(json.dumps(row, ensure_ascii=True) + "\n")
        handle.write("{not json at all\n")
        handle.write("[]\n")
    return target
