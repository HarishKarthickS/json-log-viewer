"""lnav-like TUI: navy canvas, teal timestamps, muted severity."""

from json_log_viewer.domain.level import Priority

# Navy log viewer (not charcoal journalctl, not cream paper).
BG = "#10161d"
HEADER_BG = "#17202a"
ROW_ALT = "#141b23"
CURSOR = "#1c3340"
FG = "#d6dde3"
MUTED = "#7d8b96"
TEAL = "#6a9fb5"
LINE = "#2a3640"
ROSE = "#c46b6b"
AMBER = "#c4a35a"
CRIT = "#b85c5c"
NOTICE = "#b7c4cc"
DEBUG = "#6e7b85"

PRIORITY_COLOR = {
    Priority.EMERG: CRIT,
    Priority.ALERT: CRIT,
    Priority.CRIT: CRIT,
    Priority.ERR: ROSE,
    Priority.WARNING: AMBER,
    Priority.NOTICE: NOTICE,
    Priority.INFO: FG,
    Priority.DEBUG: DEBUG,
}

TEXTUAL_CSS = """
Screen {
    background: #10161d;
    color: #d6dde3;
}

#mast {
    background: #17202a;
    color: #6a9fb5;
    height: 1;
    padding: 0 1;
    text-style: none;
}

#status {
    background: #17202a;
    color: #7d8b96;
    height: 1;
    padding: 0 1;
}

#empty {
    color: #7d8b96;
    text-align: center;
    height: 1fr;
    content-align: center middle;
}

#errbox {
    color: #c46b6b;
    background: #10161d;
    height: 1fr;
    padding: 1 2;
}

DataTable {
    background: #10161d;
    color: #d6dde3;
    height: 1fr;
}

DataTable > .datatable--header {
    background: #17202a;
    color: #7d8b96;
    text-style: none;
}

DataTable > .datatable--cursor {
    background: #1c3340;
    color: #d6dde3;
}

Input {
    background: #17202a;
    color: #d6dde3;
    border: none;
    height: 1;
    padding: 0 1;
}

Footer {
    background: #17202a;
    color: #7d8b96;
}
"""


def pri_style(priority: Priority) -> str:
    return PRIORITY_COLOR[priority]
