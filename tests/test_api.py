"""Tests for async API client."""

import pytest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.api import WeatherData, NewsItem


class TestWeatherData:
    """Tests for WeatherData dataclass."""

    def test_weather_data_creation(self):
        data = WeatherData(
            temperature=72.5,
            weather_code=0,
            wind_speed=10.5,
            humidity=45,
            daily_high=[75.0, 78.0, 80.0],
            daily_low=[55.0, 58.0, 60.0],
            daily_codes=[0, 1, 2],
            daily_dates=["2024-01-01", "2024-01-02", "2024-01-03"],
        )

        assert data.temperature == 72.5
        assert data.weather_code == 0
        assert len(data.daily_high) == 3


class TestNewsItem:
    """Tests for NewsItem dataclass."""

    def test_news_item_creation(self):
        item = NewsItem(
            title="Test Article",
            link="https://example.com/article",
            source="Test Source",
        )

        assert item.title == "Test Article"
        assert item.link == "https://example.com/article"
        assert item.source == "Test Source"


# Note: Integration tests for actual API calls would require mocking
# or a test server. Here we just test the data structures.

@pytest.mark.asyncio
async def test_weather_data_can_be_none():
    """Weather data should handle None gracefully."""
    # This is a placeholder for testing error handling
    # In real tests, we'd mock httpx and test error scenarios
    pass


@pytest.mark.asyncio
async def test_news_empty_list():
    """News should return empty list on error."""
    # Placeholder for error handling tests
    pass
