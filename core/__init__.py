"""Core module for Terminal Dashboard."""

from .models import (
    WeatherConfig,
    GitConfig,
    RSSFeed,
    PomodoroConfig,
    AppConfig,
    TodoItem,
    PomodoroState,
)
from .config import ConfigManager, get_config
from .plugin import Widget, WidgetRegistry, widget_registry

__all__ = [
    "WeatherConfig",
    "GitConfig",
    "RSSFeed",
    "PomodoroConfig",
    "AppConfig",
    "TodoItem",
    "PomodoroState",
    "ConfigManager",
    "get_config",
    "Widget",
    "WidgetRegistry",
    "widget_registry",
]
