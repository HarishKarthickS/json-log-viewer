# json-log-viewer

A Textual terminal interface for JSON line logs, with TIME, LVL, LOGGER, and MESSAGE columns, follow mode, search, and filters.

## Run

Python 3.10+.

```text
cd json-log-viewer
python -m venv .venv
.venv\Scripts\activate
pip install -e .
```

Bundled sample (includes two broken lines so parse errors show up):

```text
jlv
jlv samples\journal.jsonl
python -m json_log_viewer samples\journal.jsonl
```

Filters:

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
| `/` | search |
| `p` | minimum level (debug..emerg) |
| `f` | field filter `name=value` |
| `g` / `G` | first / last row |

Empty match: `No matching lines.` Missing file: `Cannot read file.`

## Layout

| layer | path | job |
| --- | --- | --- |
| domain | `json_log_viewer/domain` | syslog priority, record, filter spec |
| data | `json_log_viewer/data` | JSONL parse, follow cursor, seed |
| ui | `json_log_viewer/ui` | compact columns + Textual grid |

JSON objects may use `timestamp`/`ts`/`@timestamp`, `level`/`priority`/`severity`, `message`/`msg`, `unit`/`logger`/`service`. Extra keys are filterable fields.

TUI captures: `docs/tui-capture.txt`, `docs/tui-empty.txt`, `docs/tui-error.txt`.

MIT. Owner: Harish Karthick S.
