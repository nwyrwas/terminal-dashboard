"""Pydantic models for Terminal Dashboard configuration and data."""

from typing import Optional
from pydantic import BaseModel, Field, field_validator


class WeatherConfig(BaseModel):
    """Weather widget configuration."""

    city: str = "Chicago"
    latitude: float = Field(default=41.8781, ge=-90, le=90)
    longitude: float = Field(default=-87.6298, ge=-180, le=180)
    units: str = Field(default="fahrenheit", pattern="^(fahrenheit|celsius)$")

    @field_validator("city")
    @classmethod
    def city_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("City cannot be empty")
        return v.strip()


class GitConfig(BaseModel):
    """Git widget configuration."""

    repo_path: str = ""
    max_commits: int = Field(default=5, ge=1, le=20)


class RSSFeed(BaseModel):
    """RSS feed configuration."""

    name: str
    url: str
    max_items: int = Field(default=4, ge=1, le=10)

    @field_validator("url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        if not v.startswith(("http://", "https://")):
            raise ValueError("URL must start with http:// or https://")
        return v


class PomodoroConfig(BaseModel):
    """Pomodoro timer configuration."""

    work_duration: int = Field(default=25, ge=1, le=120, description="Work duration in minutes")
    break_duration: int = Field(default=5, ge=1, le=60, description="Break duration in minutes")
    long_break_duration: int = Field(default=15, ge=1, le=60, description="Long break duration")
    sessions_before_long_break: int = Field(default=4, ge=1, le=10)


class AppConfig(BaseModel):
    """Main application configuration."""

    weather: WeatherConfig = Field(default_factory=WeatherConfig)
    git: GitConfig = Field(default_factory=GitConfig)
    rss_feeds: list[RSSFeed] = Field(default_factory=lambda: [
        RSSFeed(name="Hacker News", url="https://hnrss.org/frontpage?count=5"),
        RSSFeed(name="BBC News", url="https://feeds.bbci.co.uk/news/rss.xml"),
    ])
    pomodoro: PomodoroConfig = Field(default_factory=PomodoroConfig)
    theme: str = Field(default="dark", pattern="^(dark|light)$")
    refresh_interval: float = Field(default=1.0, ge=0.5, le=10.0)


class TodoItem(BaseModel):
    """A single todo item."""

    task: str
    done: bool = False
    priority: int = Field(default=0, ge=0, le=3)
    created_at: Optional[float] = None

    @field_validator("task")
    @classmethod
    def task_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Task cannot be empty")
        return v.strip()


class PomodoroState(BaseModel):
    """Pomodoro timer state."""

    running: bool = False
    mode: str = Field(default="work", pattern="^(work|break|long_break)$")
    start_time: float = 0
    duration: int = 1500  # seconds
    sessions_completed: int = Field(default=0, ge=0)
    work_duration: int = 25
    break_duration: int = 5

    def time_remaining(self) -> float:
        """Calculate remaining time in seconds."""
        import time
        if not self.running:
            return float(self.duration)
        elapsed = time.time() - self.start_time
        return max(0, self.duration - elapsed)

    def is_complete(self) -> bool:
        """Check if current session is complete."""
        return self.running and self.time_remaining() <= 0
