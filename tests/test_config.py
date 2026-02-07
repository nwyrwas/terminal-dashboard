"""Tests for configuration management."""

import json
import pytest
from pathlib import Path
import tempfile

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.config import ConfigManager
from core.models import AppConfig, TodoItem


class TestConfigManager:
    """Tests for ConfigManager."""

    @pytest.fixture
    def temp_dir(self):
        """Create a temporary directory for test files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)

    @pytest.fixture
    def config_manager(self, temp_dir):
        """Create a ConfigManager with temp directory."""
        # Reset singleton
        ConfigManager._instance = None
        ConfigManager._config = None
        return ConfigManager(base_path=temp_dir)

    def test_creates_default_config(self, config_manager, temp_dir):
        """Should create default config file if none exists."""
        config_path = temp_dir / "config.json"
        assert config_path.exists()

        with open(config_path) as f:
            data = json.load(f)

        assert "weather" in data
        assert "git" in data
        assert "pomodoro" in data

    def test_loads_existing_config(self, temp_dir):
        """Should load existing config from file."""
        config_path = temp_dir / "config.json"
        config_data = {
            "weather": {
                "city": "Boston",
                "latitude": 42.3601,
                "longitude": -71.0589,
                "units": "fahrenheit",
            },
            "git": {"repo_path": "/test/repo", "max_commits": 5},
            "rss_feeds": [],
            "pomodoro": {
                "work_duration": 30,
                "break_duration": 10,
                "long_break_duration": 15,
                "sessions_before_long_break": 4,
            },
            "theme": "dark",
            "refresh_interval": 1.0,
        }

        with open(config_path, "w") as f:
            json.dump(config_data, f)

        ConfigManager._instance = None
        mgr = ConfigManager(base_path=temp_dir)

        assert mgr.config.weather.city == "Boston"
        assert mgr.config.pomodoro.work_duration == 30

    def test_update_weather(self, config_manager):
        """Should update weather configuration."""
        config_manager.update_weather("Seattle", 47.6062, -122.3321)

        assert config_manager.config.weather.city == "Seattle"
        assert config_manager.config.weather.latitude == 47.6062

    def test_update_pomodoro_settings(self, config_manager):
        """Should update pomodoro settings."""
        config_manager.update_pomodoro_settings(work_duration=45, break_duration=15)

        assert config_manager.config.pomodoro.work_duration == 45
        assert config_manager.config.pomodoro.break_duration == 15


class TestTodoManagement:
    """Tests for todo management."""

    @pytest.fixture
    def config_manager(self):
        """Create a ConfigManager with temp directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            ConfigManager._instance = None
            yield ConfigManager(base_path=Path(tmpdir))

    def test_add_todo(self, config_manager):
        """Should add a new todo item."""
        item = config_manager.add_todo("Test task")

        assert item.task == "Test task"
        assert item.done is False

        todos = config_manager.load_todos()
        assert len(todos) == 1
        assert todos[0].task == "Test task"

    def test_toggle_todo(self, config_manager):
        """Should toggle todo completion status."""
        config_manager.add_todo("Test task")
        config_manager.toggle_todo(0)

        todos = config_manager.load_todos()
        assert todos[0].done is True

        config_manager.toggle_todo(0)
        todos = config_manager.load_todos()
        assert todos[0].done is False

    def test_delete_todo(self, config_manager):
        """Should delete a todo item."""
        config_manager.add_todo("Task 1")
        config_manager.add_todo("Task 2")
        config_manager.delete_todo(0)

        todos = config_manager.load_todos()
        assert len(todos) == 1
        assert todos[0].task == "Task 2"


class TestPomodoroManagement:
    """Tests for pomodoro state management."""

    @pytest.fixture
    def config_manager(self):
        """Create a ConfigManager with temp directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            ConfigManager._instance = None
            yield ConfigManager(base_path=Path(tmpdir))

    def test_start_pomodoro(self, config_manager):
        """Should start pomodoro timer."""
        state = config_manager.start_pomodoro("work")

        assert state.running is True
        assert state.mode == "work"
        assert state.start_time > 0

    def test_stop_pomodoro(self, config_manager):
        """Should stop pomodoro timer."""
        config_manager.start_pomodoro()
        state = config_manager.stop_pomodoro()

        assert state.running is False

    def test_complete_session(self, config_manager):
        """Should increment sessions on completion."""
        config_manager.start_pomodoro("work")
        state = config_manager.complete_pomodoro_session()

        assert state.sessions_completed == 1
        assert state.running is False

    def test_reset_sessions(self, config_manager):
        """Should reset session counter."""
        config_manager.start_pomodoro("work")
        config_manager.complete_pomodoro_session()
        state = config_manager.reset_pomodoro_sessions()

        assert state.sessions_completed == 0
