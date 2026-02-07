"""Centralized configuration management for Terminal Dashboard."""

import json
import logging
from pathlib import Path
from typing import Optional

from pydantic import ValidationError

from .models import AppConfig, TodoItem, PomodoroState

logger = logging.getLogger(__name__)


class ConfigManager:
    """Singleton configuration manager with validation and persistence."""

    _instance: Optional["ConfigManager"] = None
    _config: Optional[AppConfig] = None
    _config_path: Path
    _todos_path: Path
    _pomodoro_path: Path

    def __new__(cls, base_path: Optional[Path] = None) -> "ConfigManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, base_path: Optional[Path] = None) -> None:
        if self._initialized:
            return

        if base_path is None:
            base_path = Path(__file__).parent.parent

        self._base_path = base_path
        self._config_path = base_path / "config.json"
        self._todos_path = base_path / "todos.json"
        self._pomodoro_path = base_path / "pomodoro.json"
        self._config = self._load_config()
        self._initialized = True

    def _load_config(self) -> AppConfig:
        """Load and validate configuration from file."""
        try:
            if self._config_path.exists():
                with open(self._config_path, "r") as f:
                    data = json.load(f)
                return AppConfig.model_validate(data)
        except (json.JSONDecodeError, ValidationError) as e:
            logger.warning(f"Config load error, using defaults: {e}")

        # Create default config
        config = AppConfig()
        self._save_config(config)
        return config

    def _save_config(self, config: AppConfig) -> None:
        """Save configuration to file."""
        with open(self._config_path, "w") as f:
            json.dump(config.model_dump(), f, indent=2)

    @property
    def config(self) -> AppConfig:
        """Get current configuration."""
        return self._config

    def update_config(self, **kwargs) -> AppConfig:
        """Update configuration with validation."""
        current_data = self._config.model_dump()

        # Deep merge updates
        for key, value in kwargs.items():
            if key in current_data:
                if isinstance(current_data[key], dict) and isinstance(value, dict):
                    current_data[key].update(value)
                else:
                    current_data[key] = value

        self._config = AppConfig.model_validate(current_data)
        self._save_config(self._config)
        return self._config

    def update_weather(self, city: str, latitude: float, longitude: float) -> None:
        """Update weather configuration."""
        self._config.weather.city = city
        self._config.weather.latitude = latitude
        self._config.weather.longitude = longitude
        self._save_config(self._config)

    def update_pomodoro_settings(
        self,
        work_duration: Optional[int] = None,
        break_duration: Optional[int] = None,
    ) -> None:
        """Update pomodoro configuration."""
        if work_duration is not None:
            self._config.pomodoro.work_duration = work_duration
        if break_duration is not None:
            self._config.pomodoro.break_duration = break_duration
        self._save_config(self._config)

    # Todo management
    def load_todos(self) -> list[TodoItem]:
        """Load todo items from file."""
        try:
            if self._todos_path.exists():
                with open(self._todos_path, "r") as f:
                    data = json.load(f)
                return [TodoItem.model_validate(item) for item in data]
        except (json.JSONDecodeError, ValidationError) as e:
            logger.warning(f"Todos load error: {e}")
        return []

    def save_todos(self, todos: list[TodoItem]) -> None:
        """Save todo items to file."""
        with open(self._todos_path, "w") as f:
            json.dump([t.model_dump() for t in todos], f, indent=2)

    def add_todo(self, task: str, priority: int = 0) -> TodoItem:
        """Add a new todo item."""
        import time
        todos = self.load_todos()
        item = TodoItem(task=task, priority=priority, created_at=time.time())
        todos.append(item)
        self.save_todos(todos)
        return item

    def toggle_todo(self, index: int) -> bool:
        """Toggle a todo item's completion status."""
        todos = self.load_todos()
        if 0 <= index < len(todos):
            todos[index].done = not todos[index].done
            self.save_todos(todos)
            return True
        return False

    def delete_todo(self, index: int) -> bool:
        """Delete a todo item."""
        todos = self.load_todos()
        if 0 <= index < len(todos):
            todos.pop(index)
            self.save_todos(todos)
            return True
        return False

    # Pomodoro state management
    def load_pomodoro_state(self) -> PomodoroState:
        """Load pomodoro state from file."""
        try:
            if self._pomodoro_path.exists():
                with open(self._pomodoro_path, "r") as f:
                    data = json.load(f)
                return PomodoroState.model_validate(data)
        except (json.JSONDecodeError, ValidationError) as e:
            logger.warning(f"Pomodoro state load error: {e}")
        return PomodoroState()

    def save_pomodoro_state(self, state: PomodoroState) -> None:
        """Save pomodoro state to file."""
        with open(self._pomodoro_path, "w") as f:
            json.dump(state.model_dump(), f, indent=2)

    def start_pomodoro(self, mode: str = "work") -> PomodoroState:
        """Start the pomodoro timer."""
        import time
        state = self.load_pomodoro_state()
        duration = (
            self._config.pomodoro.work_duration
            if mode == "work"
            else self._config.pomodoro.break_duration
        )
        state.running = True
        state.mode = mode
        state.start_time = time.time()
        state.duration = duration * 60
        self.save_pomodoro_state(state)
        return state

    def stop_pomodoro(self) -> PomodoroState:
        """Stop the pomodoro timer."""
        state = self.load_pomodoro_state()
        state.running = False
        self.save_pomodoro_state(state)
        return state

    def complete_pomodoro_session(self) -> PomodoroState:
        """Mark current session as complete."""
        state = self.load_pomodoro_state()
        if state.mode == "work":
            state.sessions_completed += 1
        state.running = False
        self.save_pomodoro_state(state)
        return state

    def reset_pomodoro_sessions(self) -> PomodoroState:
        """Reset session counter."""
        state = self.load_pomodoro_state()
        state.sessions_completed = 0
        state.running = False
        self.save_pomodoro_state(state)
        return state

    def reload(self) -> None:
        """Reload configuration from disk."""
        self._config = self._load_config()


# Global config accessor
_config_manager: Optional[ConfigManager] = None


def get_config() -> ConfigManager:
    """Get the global configuration manager instance."""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager
