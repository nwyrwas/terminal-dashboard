"""In-app settings screen for Terminal Dashboard."""

from textual.app import ComposeResult
from textual.containers import Container, Vertical, Horizontal
from textual.screen import ModalScreen
from textual.widgets import Static, Input, Button, Select, Label
from textual.binding import Binding
from rich.panel import Panel
from rich.text import Text

from .config import get_config


class SettingsScreen(ModalScreen):
    """Modal screen for configuring dashboard settings."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
        Binding("ctrl+s", "save", "Save"),
    ]

    CSS = """
    SettingsScreen {
        align: center middle;
    }

    #settings-dialog {
        width: 70;
        height: 30;
        border: solid cyan;
        background: $surface;
        padding: 1 2;
    }

    #settings-title {
        text-align: center;
        text-style: bold;
        color: cyan;
        margin-bottom: 1;
    }

    .settings-section {
        margin-bottom: 1;
        padding: 1;
        border: solid $primary-background;
    }

    .section-title {
        text-style: bold;
        margin-bottom: 1;
    }

    .settings-row {
        height: 3;
        margin-bottom: 1;
    }

    .settings-label {
        width: 20;
        padding-top: 1;
    }

    .settings-input {
        width: 40;
    }

    #button-row {
        height: 3;
        margin-top: 1;
        align: center middle;
    }

    Button {
        margin: 0 1;
    }
    """

    def compose(self) -> ComposeResult:
        config = get_config().config

        yield Container(
            Static("Dashboard Settings", id="settings-title"),

            # Weather Section
            Vertical(
                Static("Weather", classes="section-title"),
                Horizontal(
                    Static("City:", classes="settings-label"),
                    Input(
                        value=config.weather.city,
                        placeholder="City name",
                        id="weather-city",
                        classes="settings-input",
                    ),
                    classes="settings-row",
                ),
                Horizontal(
                    Static("Latitude:", classes="settings-label"),
                    Input(
                        value=str(config.weather.latitude),
                        placeholder="e.g., 41.8781",
                        id="weather-lat",
                        classes="settings-input",
                    ),
                    classes="settings-row",
                ),
                Horizontal(
                    Static("Longitude:", classes="settings-label"),
                    Input(
                        value=str(config.weather.longitude),
                        placeholder="e.g., -87.6298",
                        id="weather-lon",
                        classes="settings-input",
                    ),
                    classes="settings-row",
                ),
                classes="settings-section",
            ),

            # Pomodoro Section
            Vertical(
                Static("Pomodoro Timer", classes="section-title"),
                Horizontal(
                    Static("Work (min):", classes="settings-label"),
                    Input(
                        value=str(config.pomodoro.work_duration),
                        placeholder="25",
                        id="pomo-work",
                        classes="settings-input",
                    ),
                    classes="settings-row",
                ),
                Horizontal(
                    Static("Break (min):", classes="settings-label"),
                    Input(
                        value=str(config.pomodoro.break_duration),
                        placeholder="5",
                        id="pomo-break",
                        classes="settings-input",
                    ),
                    classes="settings-row",
                ),
                classes="settings-section",
            ),

            # Git Section
            Vertical(
                Static("Git Repository", classes="section-title"),
                Horizontal(
                    Static("Repo Path:", classes="settings-label"),
                    Input(
                        value=config.git.repo_path,
                        placeholder="/path/to/repo (optional)",
                        id="git-path",
                        classes="settings-input",
                    ),
                    classes="settings-row",
                ),
                classes="settings-section",
            ),

            # Buttons
            Horizontal(
                Button("Save", variant="primary", id="save-btn"),
                Button("Cancel", variant="default", id="cancel-btn"),
                id="button-row",
            ),

            id="settings-dialog",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "save-btn":
            self._save_settings()
        elif event.button.id == "cancel-btn":
            self.app.pop_screen()

    def action_cancel(self) -> None:
        self.app.pop_screen()

    def action_save(self) -> None:
        self._save_settings()

    def _save_settings(self) -> None:
        """Validate and save settings."""
        config_mgr = get_config()

        try:
            # Get input values
            city = self.query_one("#weather-city", Input).value.strip()
            lat_str = self.query_one("#weather-lat", Input).value.strip()
            lon_str = self.query_one("#weather-lon", Input).value.strip()
            work_str = self.query_one("#pomo-work", Input).value.strip()
            break_str = self.query_one("#pomo-break", Input).value.strip()
            git_path = self.query_one("#git-path", Input).value.strip()

            # Validate and convert
            latitude = float(lat_str) if lat_str else config_mgr.config.weather.latitude
            longitude = float(lon_str) if lon_str else config_mgr.config.weather.longitude
            work_duration = int(work_str) if work_str else config_mgr.config.pomodoro.work_duration
            break_duration = int(break_str) if break_str else config_mgr.config.pomodoro.break_duration

            # Validate ranges
            if not -90 <= latitude <= 90:
                self.notify("Latitude must be between -90 and 90", severity="error")
                return
            if not -180 <= longitude <= 180:
                self.notify("Longitude must be between -180 and 180", severity="error")
                return
            if not 1 <= work_duration <= 120:
                self.notify("Work duration must be 1-120 minutes", severity="error")
                return
            if not 1 <= break_duration <= 60:
                self.notify("Break duration must be 1-60 minutes", severity="error")
                return

            # Update config
            config_mgr.config.weather.city = city or "Chicago"
            config_mgr.config.weather.latitude = latitude
            config_mgr.config.weather.longitude = longitude
            config_mgr.config.pomodoro.work_duration = work_duration
            config_mgr.config.pomodoro.break_duration = break_duration
            config_mgr.config.git.repo_path = git_path

            # Save to disk
            config_mgr._save_config(config_mgr.config)

            self.notify("Settings saved!", severity="information")
            self.app.pop_screen()

        except ValueError as e:
            self.notify(f"Invalid input: {e}", severity="error")
