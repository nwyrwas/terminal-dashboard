"""Tests for Pydantic models."""

import pytest
from pydantic import ValidationError

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.models import (
    WeatherConfig,
    GitConfig,
    RSSFeed,
    PomodoroConfig,
    AppConfig,
    TodoItem,
    PomodoroState,
)


class TestWeatherConfig:
    """Tests for WeatherConfig model."""

    def test_default_values(self):
        config = WeatherConfig()
        assert config.city == "Chicago"
        assert config.latitude == 41.8781
        assert config.longitude == -87.6298
        assert config.units == "fahrenheit"

    def test_custom_values(self):
        config = WeatherConfig(
            city="New York",
            latitude=40.7128,
            longitude=-74.0060,
            units="celsius",
        )
        assert config.city == "New York"
        assert config.latitude == 40.7128
        assert config.units == "celsius"

    def test_invalid_latitude(self):
        with pytest.raises(ValidationError):
            WeatherConfig(latitude=100)  # Out of range

    def test_invalid_longitude(self):
        with pytest.raises(ValidationError):
            WeatherConfig(longitude=200)  # Out of range

    def test_empty_city_rejected(self):
        with pytest.raises(ValidationError):
            WeatherConfig(city="   ")

    def test_invalid_units(self):
        with pytest.raises(ValidationError):
            WeatherConfig(units="kelvin")


class TestRSSFeed:
    """Tests for RSSFeed model."""

    def test_valid_feed(self):
        feed = RSSFeed(name="Test", url="https://example.com/feed.xml")
        assert feed.name == "Test"
        assert feed.max_items == 4

    def test_invalid_url(self):
        with pytest.raises(ValidationError):
            RSSFeed(name="Test", url="not-a-url")

    def test_custom_max_items(self):
        feed = RSSFeed(name="Test", url="https://example.com/feed.xml", max_items=10)
        assert feed.max_items == 10

    def test_max_items_range(self):
        with pytest.raises(ValidationError):
            RSSFeed(name="Test", url="https://example.com", max_items=100)


class TestTodoItem:
    """Tests for TodoItem model."""

    def test_default_values(self):
        item = TodoItem(task="Test task")
        assert item.task == "Test task"
        assert item.done is False
        assert item.priority == 0

    def test_empty_task_rejected(self):
        with pytest.raises(ValidationError):
            TodoItem(task="")

    def test_task_stripped(self):
        item = TodoItem(task="  Test task  ")
        assert item.task == "Test task"

    def test_priority_range(self):
        item = TodoItem(task="Test", priority=3)
        assert item.priority == 3

        with pytest.raises(ValidationError):
            TodoItem(task="Test", priority=5)


class TestPomodoroState:
    """Tests for PomodoroState model."""

    def test_default_values(self):
        state = PomodoroState()
        assert state.running is False
        assert state.mode == "work"
        assert state.sessions_completed == 0

    def test_time_remaining_not_running(self):
        state = PomodoroState(duration=1500)
        assert state.time_remaining() == 1500.0

    def test_is_complete(self):
        state = PomodoroState(running=False)
        assert state.is_complete() is False

    def test_invalid_mode(self):
        with pytest.raises(ValidationError):
            PomodoroState(mode="invalid")


class TestAppConfig:
    """Tests for AppConfig model."""

    def test_default_config(self):
        config = AppConfig()
        assert isinstance(config.weather, WeatherConfig)
        assert isinstance(config.git, GitConfig)
        assert isinstance(config.pomodoro, PomodoroConfig)
        assert len(config.rss_feeds) == 2

    def test_nested_validation(self):
        config = AppConfig(
            weather={"city": "Boston", "latitude": 42.3601, "longitude": -71.0589}
        )
        assert config.weather.city == "Boston"

    def test_serialization(self):
        config = AppConfig()
        data = config.model_dump()
        assert "weather" in data
        assert "git" in data
        assert "pomodoro" in data

        # Should be able to recreate from dict
        restored = AppConfig.model_validate(data)
        assert restored.weather.city == config.weather.city
