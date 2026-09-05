"""journalctl TUI chrome: charcoal, gray timestamps, white/yellow/red PRI."""

from json_log_viewer.domain.level import Priority

# Surfaces: charcoal, not navy man-page, not cream paper.
BG = "#1a1a1a"
HEADER_BG = "#2b2b2b"
ROW_ALT = "#202020"
CURSOR = "#3a3a3a"
FG = "#e6e6e6"
MUTED = "#8c8c8c"
LINE = "#4a4a4a"
RED = "#e23d3d"
YELLOW = "#e6c200"
WHITE = "#f2f2f2"
GRAY = "#7a7a7a"

PRIORITY_COLOR = {
    Priority.EMERG: RED,
    Priority.ALERT: RED,
    Priority.CRIT: RED,
    Priority.ERR: RED,
    Priority.WARNING: YELLOW,
    Priority.NOTICE: WHITE,
    Priority.INFO: WHITE,
    Priority.DEBUG: GRAY,
}

TEXTUAL_CSS = """
Screen {
    background: #1a1a1a;
    color: #e6e6e6;
}

#mast {
    background: #2b2b2b;
    color: #c8c8c8;
    height: 1;
    padding: 0 1;
    text-style: none;
}

#status {
    background: #2b2b2b;
    color: #8c8c8c;
    height: 1;
    padding: 0 1;
}

#empty {
    color: #8c8c8c;
    text-align: center;
    height: 1fr;
    content-align: center middle;
}

#errbox {
    color: #e23d3d;
    background: #1a1a1a;
    height: 1fr;
    padding: 2 2;
}

DataTable {
    background: #1a1a1a;
    color: #e6e6e6;
    height: 1fr;
}

DataTable > .datatable--header {
    background: #2b2b2b;
    color: #8c8c8c;
    text-style: none;
}

DataTable > .datatable--cursor {
    background: #3a3a3a;
    color: #f2f2f2;
}

Input {
    background: #2b2b2b;
    color: #e6e6e6;
    border: none;
    height: 1;
    padding: 0 1;
}

Footer {
    background: #2b2b2b;
    color: #8c8c8c;
}
"""


def pri_style(priority: Priority) -> str:
    return PRIORITY_COLOR[priority]
