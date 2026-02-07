#!/usr/bin/env python3
"""
Terminal Dashboard - An interactive terminal dashboard with keyboard controls.

Keyboard Shortcuts:
  p - Start/Stop Pomodoro timer
  r - Reset Pomodoro sessions
  a - Add new todo item
  d - Delete selected todo
  space - Toggle todo complete
  j/k/↑/↓ - Navigate todos
  s - Open settings
  q - Quit dashboard
"""

import asyncio
import time
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Static, Footer, Input
from textual.binding import Binding
from textual.screen import ModalScreen
from rich.panel import Panel
from rich.text import Text

# Core imports
from core.config import get_config, ConfigManager
from core.settings import SettingsScreen
from core.models import TodoItem

# Widget imports (still using rich panels)
from widgets.system import get_system_panel
from widgets.git import get_git_panel
from widgets.weather import get_weather_panel
from widgets.calendar import get_calendar_panel
from widgets.network import get_network_panel
from widgets.processes import get_processes_panel
from widgets.news import get_news_panel
from widgets.battery import get_battery_panel


class AddTodoScreen(ModalScreen):
    """Modal screen for adding a new todo."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
    ]

    CSS = """
    AddTodoScreen {
        align: center middle;
    }

    #add-todo-dialog {
        width: 50;
        height: 9;
        border: solid green;
        background: $surface;
        padding: 1 2;
    }

    #add-todo-title {
        text-align: center;
        text-style: bold;
        margin-bottom: 1;
    }

    #add-todo-hint {
        text-align: center;
        color: $text-muted;
        margin-top: 1;
    }

    #todo-input {
        width: 100%;
    }
    """

    def compose(self) -> ComposeResult:
        yield Container(
            Static("Add New Todo", id="add-todo-title"),
            Input(placeholder="Enter task...", id="todo-input"),
            Static("Press Enter to add, Escape to cancel", id="add-todo-hint"),
            id="add-todo-dialog",
        )

    def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.value.strip():
            get_config().add_todo(event.value.strip())
        self.app.pop_screen()

    def action_cancel(self) -> None:
        self.app.pop_screen()


class WidgetPanel(Static):
    """A widget panel that updates periodically."""

    def __init__(self, widget_func, update_interval: float = 1.0, **kwargs):
        super().__init__(**kwargs)
        self.widget_func = widget_func
        self.update_interval = update_interval

    def on_mount(self) -> None:
        self.set_interval(self.update_interval, self.refresh_content)
        self.refresh_content()

    def refresh_content(self) -> None:
        try:
            self.update(self.widget_func())
        except Exception as e:
            self.update(Panel(
                Text(f"Error: {e}", style="red"),
                title="[bold]Error[/]",
                border_style="red",
            ))


class CachedWidgetPanel(Static):
    """A widget panel that caches content and updates less frequently."""

    def __init__(self, widget_func, cache_seconds: float = 300, **kwargs):
        super().__init__(**kwargs)
        self.widget_func = widget_func
        self.cache_seconds = cache_seconds
        self._cached_content = None
        self._last_update = 0

    def on_mount(self) -> None:
        self.set_interval(10, self.check_refresh)
        self.refresh_content()

    def check_refresh(self) -> None:
        if time.time() - self._last_update > self.cache_seconds:
            self.refresh_content()

    def refresh_content(self) -> None:
        try:
            self._cached_content = self.widget_func()
            self._last_update = time.time()
            self.update(self._cached_content)
        except Exception as e:
            self.update(Panel(
                Text(f"Error: {e}", style="red"),
                title="[bold]Error[/]",
                border_style="red",
            ))


class TodoPanel(Static):
    """Interactive todo panel with selection."""

    selected_index = 0

    def on_mount(self) -> None:
        self.set_interval(1, self.refresh_content)
        self.refresh_content()

    def refresh_content(self) -> None:
        config = get_config()
        todos = config.load_todos()
        content = Text()

        if not todos:
            content.append("No tasks yet\n\n", style="dim italic")
            content.append("[a] Add task", style="cyan")
            self.update(Panel(content, title="[bold]Todo List[/]", border_style="magenta"))
            return

        total = len(todos)
        done = sum(1 for t in todos if t.done)
        content.append(f"Progress: {done}/{total}\n\n", style="cyan")

        for i, todo in enumerate(todos[:8]):
            task = todo.task
            is_done = todo.done
            is_selected = i == self.selected_index

            prefix = "→ " if is_selected else "  "

            if is_done:
                content.append(prefix, style="green bold" if is_selected else "")
                content.append("✓ ", style="green")
                content.append(f"{task}\n", style="dim strike")
            else:
                content.append(prefix, style="yellow bold" if is_selected else "")
                content.append("○ ", style="yellow")
                if len(task) > 28:
                    task = task[:25] + "..."
                style = "white bold" if is_selected else "white"
                content.append(f"{task}\n", style=style)

        if len(todos) > 8:
            remaining = len(todos) - 8
            content.append(f"\n  +{remaining} more...", style="dim")

        content.append("\n[a]dd [space]toggle [d]el", style="dim")

        self.update(Panel(content, title="[bold]Todo List[/]", border_style="magenta"))

    def move_up(self) -> None:
        todos = get_config().load_todos()
        if todos and self.selected_index > 0:
            self.selected_index -= 1
            self.refresh_content()

    def move_down(self) -> None:
        todos = get_config().load_todos()
        if todos and self.selected_index < min(len(todos) - 1, 7):
            self.selected_index += 1
            self.refresh_content()

    def toggle_selected(self) -> None:
        get_config().toggle_todo(self.selected_index)
        self.refresh_content()

    def delete_selected(self) -> None:
        config = get_config()
        todos = config.load_todos()
        if config.delete_todo(self.selected_index):
            if self.selected_index >= len(todos) - 1 and self.selected_index > 0:
                self.selected_index -= 1
        self.refresh_content()


class PomodoroPanel(Static):
    """Interactive pomodoro panel."""

    def on_mount(self) -> None:
        self.set_interval(1, self.refresh_content)
        self.refresh_content()

    def refresh_content(self) -> None:
        config = get_config()
        state = config.load_pomodoro_state()
        pomo_config = config.config.pomodoro
        content = Text()

        sessions = state.sessions_completed

        # Session indicator (tomatoes)
        content.append("Sessions: ", style="cyan")
        if sessions > 0:
            tomatoes = "🍅 " * min(sessions, 8)
            content.append(f"{tomatoes}", style="")
            if sessions > 8:
                content.append(f"+{sessions - 8}", style="dim")
        else:
            content.append("None yet", style="dim")
        content.append("\n\n")

        if state.running:
            remaining = state.time_remaining()

            if remaining <= 0:
                # Timer finished
                if state.mode == "work":
                    content.append("🎉 Work complete!\n", style="green bold")
                    content.append("Press [p] for break\n", style="dim")
                else:
                    content.append("☕ Break over!\n", style="yellow bold")
                    content.append("Press [p] to focus\n", style="dim")
                config.complete_pomodoro_session()
            else:
                # Timer running
                if state.mode == "work":
                    content.append("🔴 FOCUSING\n", style="red bold")
                else:
                    content.append("🟢 BREAK\n", style="green bold")

                mins = int(remaining) // 60
                secs = int(remaining) % 60
                time_str = f"{mins:02d}:{secs:02d}"
                content.append(f"\n  {time_str}\n", style="white bold")

                # Progress bar
                total = state.duration
                progress = (total - remaining) / total * 100
                bar_width = 20
                filled = int(bar_width * progress / 100)
                bar = "█" * filled + "░" * (bar_width - filled)
                color = "red" if state.mode == "work" else "green"
                content.append(f"\n  [{color}]{bar}[/]")
        else:
            # Timer not running
            content.append("⏸️  Ready\n\n", style="dim")
            content.append(
                f"Work: {pomo_config.work_duration}min | "
                f"Break: {pomo_config.break_duration}min\n\n",
                style="dim"
            )
            content.append("[p] Start  [r] Reset", style="cyan")

        self.update(Panel(content, title="[bold]Pomodoro[/]", border_style="red"))

    def toggle_timer(self) -> None:
        config = get_config()
        state = config.load_pomodoro_state()
        if state.running:
            config.stop_pomodoro()
        else:
            config.start_pomodoro("work")
        self.refresh_content()

    def reset(self) -> None:
        get_config().reset_pomodoro_sessions()
        self.refresh_content()


class Dashboard(App):
    """Interactive Terminal Dashboard."""

    CSS = """
    Screen {
        layout: grid;
        grid-size: 4;
        grid-rows: 3 1fr 1fr 1fr;
    }

    #header {
        column-span: 4;
        height: 3;
    }

    .widget {
        height: 100%;
    }
    """

    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("p", "toggle_pomodoro", "Pomodoro"),
        Binding("r", "reset_pomodoro", "Reset"),
        Binding("a", "add_todo", "Add Todo"),
        Binding("d", "delete_todo", "Delete"),
        Binding("space", "toggle_todo", "Toggle"),
        Binding("s", "open_settings", "Settings"),
        Binding("j", "todo_down", "Down", show=False),
        Binding("k", "todo_up", "Up", show=False),
        Binding("down", "todo_down", "Down", show=False),
        Binding("up", "todo_up", "Up", show=False),
    ]

    def __init__(self):
        super().__init__()
        # Initialize config manager
        self._config = get_config()

    def compose(self) -> ComposeResult:
        config = self._config.config

        # Header
        yield Static(self.create_header(), id="header")

        # Row 1: System, Network, Pomodoro, Calendar
        yield WidgetPanel(get_system_panel, update_interval=1.0, classes="widget")
        yield WidgetPanel(get_network_panel, update_interval=1.0, classes="widget")
        self.pomodoro_panel = PomodoroPanel(classes="widget")
        yield self.pomodoro_panel
        yield WidgetPanel(get_calendar_panel, update_interval=1.0, classes="widget")

        # Row 2: Battery, Processes, Todo, Weather
        yield WidgetPanel(get_battery_panel, update_interval=5.0, classes="widget")
        yield WidgetPanel(get_processes_panel, update_interval=2.0, classes="widget")
        self.todo_panel = TodoPanel(classes="widget")
        yield self.todo_panel
        yield CachedWidgetPanel(get_weather_panel, cache_seconds=300, classes="widget")

        # Row 3: Git, empty, News, empty
        yield WidgetPanel(get_git_panel, update_interval=5.0, classes="widget")
        yield Static()
        yield CachedWidgetPanel(get_news_panel, cache_seconds=600, classes="widget")
        yield Static()

        yield Footer()

    def create_header(self) -> Panel:
        config = self._config.config
        header_text = Text()
        header_text.append("Terminal Dashboard", style="bold white")
        header_text.append("  |  ", style="dim")
        header_text.append(config.weather.city, style="cyan")
        header_text.append("  |  ", style="dim")
        header_text.append("[p]omo [a]dd [s]ettings [q]uit", style="dim")
        return Panel(header_text, style="bold blue", height=3)

    def action_toggle_pomodoro(self) -> None:
        self.pomodoro_panel.toggle_timer()

    def action_reset_pomodoro(self) -> None:
        self.pomodoro_panel.reset()

    def action_add_todo(self) -> None:
        self.push_screen(AddTodoScreen())

    def action_delete_todo(self) -> None:
        self.todo_panel.delete_selected()

    def action_toggle_todo(self) -> None:
        self.todo_panel.toggle_selected()

    def action_todo_up(self) -> None:
        self.todo_panel.move_up()

    def action_todo_down(self) -> None:
        self.todo_panel.move_down()

    def action_open_settings(self) -> None:
        self.push_screen(SettingsScreen())


def main():
    app = Dashboard()
    app.run()


if __name__ == "__main__":
    main()
