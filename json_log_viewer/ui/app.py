from __future__ import annotations

from pathlib import Path

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.widgets import DataTable, Footer, Input, Static

from json_log_viewer.data.source import FollowCursor, SourceError
from json_log_viewer.domain.filters import FilterSpec, parse_field_expr
from json_log_viewer.domain.level import Priority, parse_priority
from json_log_viewer.domain.record import LogRecord
from json_log_viewer.ui.table import clip, histogram, level_label
from json_log_viewer.ui.theme import TEAL, TEXTUAL_CSS, pri_style


class JournalApp(App[None]):
    """Compact JSON log table: TIME / LVL / LOGGER / MESSAGE."""

    CSS = TEXTUAL_CSS
    TITLE = "jlv"
    BINDINGS = [
        Binding("q", "quit", "quit"),
        Binding("space", "toggle_follow", "follow"),
        Binding("slash", "focus_search", "search"),
        Binding("p", "focus_pri", "level"),
        Binding("f", "focus_field", "field"),
        Binding("escape", "clear_prompt", "esc", show=False),
        Binding("g", "go_top", "top", show=False),
        Binding("G", "go_bottom", "end", show=False),
    ]

    def __init__(
        self,
        path: Path,
        spec: FilterSpec,
        follow: bool = True,
    ) -> None:
        super().__init__()
        self._path = path
        self._spec = spec
        self._follow = follow
        self._cursor = FollowCursor(path)
        self._records: list[LogRecord] = []
        self._error: str | None = None
        self._prompt_mode: str | None = None

    def compose(self) -> ComposeResult:
        yield Static(id="mast")
        yield DataTable(id="grid", cursor_type="row", zebra_stripes=True)
        yield Static(id="empty")
        yield Static(id="errbox")
        yield Input(placeholder="", id="prompt")
        yield Static(id="status")
        yield Footer()

    def on_mount(self) -> None:
        table = self.query_one("#grid", DataTable)
        table.add_columns("TIME", "LVL", "LOGGER", "MESSAGE")
        table.show_header = True
        table.cursor_type = "row"
        self.query_one("#prompt", Input).display = False
        self.set_interval(0.4, self._tick)
        self._reload(from_start=True)
        self._paint()

    def _tick(self) -> None:
        if self._error or not self._follow:
            return
        try:
            fresh = self._cursor.poll()
        except SourceError as exc:
            self._error = str(exc)
            self._paint()
            return
        if fresh:
            self._records.extend(fresh)
            self._paint(keep_cursor=True)

    def _reload(self, from_start: bool = False) -> None:
        try:
            self._records = self._cursor.catch_up() if from_start else list(self._records)
            self._error = None
        except SourceError as exc:
            self._records = []
            self._error = str(exc)

    def _visible(self) -> list[LogRecord]:
        return [row for row in self._records if self._spec.matches(row)]

    def _paint(self, keep_cursor: bool = False) -> None:
        mast = self.query_one("#mast", Static)
        status = self.query_one("#status", Static)
        table = self.query_one("#grid", DataTable)
        empty = self.query_one("#empty", Static)
        errbox = self.query_one("#errbox", Static)
        follow = "follow" if self._follow else "paused"
        mast.update(
            f"jlv  {self._path.name}  {follow}  "
            + "  ".join(self._spec.status_bits())
        )
        if self._error:
            table.display = False
            empty.display = False
            errbox.display = True
            errbox.update(f"Cannot read file.\n{self._error}\n\nq quit")
            status.update("file unreadable")
            return
        errbox.display = False
        visible = self._visible()
        cursor_row = table.cursor_row if keep_cursor else 0
        table.clear()
        if not visible:
            table.display = False
            empty.display = True
            empty.update("No matching lines.")
            status.update("0 lines  / search  p level  f field  space follow")
            return
        empty.display = False
        table.display = True
        for record in visible:
            color = pri_style(record.priority)
            table.add_row(
                f"[{TEAL}]{clip(record.time_column, 16)}[/]",
                f"[{color}]{clip(level_label(record), 7)}[/]",
                clip(record.unit, 16),
                clip(record.message, 80),
                key=str(id(record)),
            )
        try:
            table.move_cursor(row=min(cursor_row, len(visible) - 1))
        except Exception:
            pass
        broken = sum(1 for row in visible if row.parse_error)
        extra = f"  {broken} parse errors" if broken else ""
        hist = histogram(visible)
        hist_bit = f"  {hist}" if hist else ""
        status.update(f"{len(visible)} lines{hist_bit}{extra}  q quit  g/G jump")

    def action_toggle_follow(self) -> None:
        self._follow = not self._follow
        self._paint(keep_cursor=True)

    def action_focus_search(self) -> None:
        self._open_prompt("search", "/")

    def action_focus_pri(self) -> None:
        self._open_prompt("pri", "level (debug..emerg)")

    def action_focus_field(self) -> None:
        self._open_prompt("field", "name=value")

    def action_clear_prompt(self) -> None:
        prompt = self.query_one("#prompt", Input)
        prompt.display = False
        prompt.blur()
        self._prompt_mode = None

    def action_go_top(self) -> None:
        self.query_one("#grid", DataTable).move_cursor(row=0)

    def action_go_bottom(self) -> None:
        table = self.query_one("#grid", DataTable)
        if table.row_count:
            table.move_cursor(row=table.row_count - 1)

    def _open_prompt(self, mode: str, placeholder: str) -> None:
        self._prompt_mode = mode
        prompt = self.query_one("#prompt", Input)
        prompt.display = True
        prompt.placeholder = placeholder
        prompt.value = ""
        prompt.focus()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        mode = self._prompt_mode
        text = event.value.strip()
        self.action_clear_prompt()
        if mode == "search":
            self._spec = FilterSpec(
                min_priority=self._spec.min_priority,
                field_name=self._spec.field_name,
                field_value=self._spec.field_value,
                needle=text,
            )
        elif mode == "pri":
            pri = parse_priority(text) if text else None
            if text == "":
                pri = None
            elif text.lower() in {"all", "*"}:
                pri = Priority.DEBUG
            self._spec = FilterSpec(
                min_priority=pri,
                field_name=self._spec.field_name,
                field_value=self._spec.field_value,
                needle=self._spec.needle,
            )
        elif mode == "field":
            name = value = None
            if text:
                try:
                    name, value = parse_field_expr(text)
                except ValueError:
                    self.query_one("#status", Static).update(
                        "field filter must look like name=value"
                    )
                    return
            self._spec = FilterSpec(
                min_priority=self._spec.min_priority,
                field_name=name,
                field_value=value,
                needle=self._spec.needle,
            )
        self._paint()
