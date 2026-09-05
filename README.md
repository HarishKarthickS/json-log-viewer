# json-log-viewer

Compact **journalctl** TUI for JSON line logs. Charcoal screen, gray timestamps, white info, yellow warnings, red errors. Not a man page, not a web console.

## Run

Python 3.10+.

```text
cd json-log-viewer
python -m venv .venv
.venv\Scripts\activate
pip install -e .
```

Bundled journal (includes two broken lines so parse errors show up):

```text
jlv
jlv samples\journal.jsonl
python -m json_log_viewer samples\journal.jsonl
```

Filters (same ideas as `journalctl -p` and `FIELD=value`):

```text
jlv samples\journal.jsonl -p warning
jlv samples\journal.jsonl --field service=api
jlv samples\journal.jsonl -g oom --no-follow
jlv samples\journal.jsonl --dump
```

Rewrite the seed file:

```text
jlv --write-sample
```

## Keys

| key | action |
| --- | --- |
| `q` | quit |
| `space` | follow on/off |
| `/` | message needle |
| `p` | priority ceiling (debug..emerg) |
| `f` | field filter `name=value` |
| `g` / `G` | first / last row |

Empty match: `-- No entries --`. Missing file: `Failed to open journal: …`.

## Layout

| layer | path | job |
| --- | --- | --- |
| domain | `json_log_viewer/domain` | syslog priority, record, filter spec |
| data | `json_log_viewer/data` | JSONL parse, follow cursor, seed |
| ui | `json_log_viewer/ui` | compact columns + Textual grid |

JSON objects may use `timestamp`/`ts`/`@timestamp`, `level`/`priority`/`severity`, `message`/`msg`, `unit`/`logger`/`service`. Extra keys are filterable fields.

TUI captures: `docs/tui-capture.txt`, `docs/tui-empty.txt`, `docs/tui-error.txt`.

MIT. Owner: Harish Karthick S.
