"""Async API client for external services."""

import asyncio
import logging
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from typing import Optional

import httpx

from .config import get_config

logger = logging.getLogger(__name__)

# Global async client (reusable)
_client: Optional[httpx.AsyncClient] = None


async def get_client() -> httpx.AsyncClient:
    """Get or create the global async HTTP client."""
    global _client
    if _client is None or _client.is_closed:
        _client = httpx.AsyncClient(
            timeout=httpx.Timeout(10.0, connect=5.0),
            follow_redirects=True,
        )
    return _client


async def close_client() -> None:
    """Close the global HTTP client."""
    global _client
    if _client and not _client.is_closed:
        await _client.aclose()
        _client = None


@dataclass
class WeatherData:
    """Weather data from API."""

    temperature: float
    weather_code: int
    wind_speed: float
    humidity: int
    daily_high: list[float]
    daily_low: list[float]
    daily_codes: list[int]
    daily_dates: list[str]


async def fetch_weather(
    latitude: float,
    longitude: float,
    units: str = "fahrenheit",
) -> Optional[WeatherData]:
    """Fetch weather data asynchronously."""
    try:
        client = await get_client()
        temp_unit = "fahrenheit" if units == "fahrenheit" else "celsius"

        url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={latitude}&longitude={longitude}"
            f"&current=temperature_2m,weather_code,wind_speed_10m,relative_humidity_2m"
            f"&daily=temperature_2m_max,temperature_2m_min,weather_code"
            f"&temperature_unit={temp_unit}"
            f"&wind_speed_unit=mph"
            f"&timezone=auto"
            f"&forecast_days=3"
        )

        response = await client.get(url)
        response.raise_for_status()
        data = response.json()

        current = data.get("current", {})
        daily = data.get("daily", {})

        return WeatherData(
            temperature=current.get("temperature_2m", 0),
            weather_code=current.get("weather_code", 0),
            wind_speed=current.get("wind_speed_10m", 0),
            humidity=current.get("relative_humidity_2m", 0),
            daily_high=daily.get("temperature_2m_max", []),
            daily_low=daily.get("temperature_2m_min", []),
            daily_codes=daily.get("weather_code", []),
            daily_dates=daily.get("time", []),
        )

    except httpx.HTTPError as e:
        logger.error(f"Weather API error: {e}")
        return None


@dataclass
class NewsItem:
    """A single news item."""

    title: str
    link: str
    source: str


async def fetch_rss_feed(
    url: str,
    source_name: str,
    limit: int = 4,
) -> list[NewsItem]:
    """Fetch and parse an RSS feed asynchronously."""
    items = []
    try:
        client = await get_client()
        response = await client.get(url)
        response.raise_for_status()

        root = ET.fromstring(response.content)

        # Handle RSS format
        for item in root.findall(".//item")[:limit]:
            title = item.find("title")
            link = item.find("link")
            if title is not None and title.text:
                items.append(
                    NewsItem(
                        title=title.text.strip(),
                        link=link.text.strip() if link is not None and link.text else "",
                        source=source_name,
                    )
                )

        # Handle Atom format (if no RSS items found)
        if not items:
            ns = {"atom": "http://www.w3.org/2005/Atom"}
            for entry in root.findall(".//atom:entry", ns)[:limit]:
                title = entry.find("atom:title", ns)
                link = entry.find("atom:link", ns)
                link_href = link.get("href") if link is not None else ""
                if title is not None and title.text:
                    items.append(
                        NewsItem(
                            title=title.text.strip(),
                            link=link_href,
                            source=source_name,
                        )
                    )

    except (httpx.HTTPError, ET.ParseError) as e:
        logger.error(f"RSS fetch error for {source_name}: {e}")

    return items


async def fetch_all_news() -> list[NewsItem]:
    """Fetch all configured RSS feeds in parallel."""
    config = get_config()
    feeds = config.config.rss_feeds

    if not feeds:
        return []

    tasks = [
        fetch_rss_feed(feed.url, feed.name, feed.max_items)
        for feed in feeds
    ]

    results = await asyncio.gather(*tasks, return_exceptions=True)

    all_items = []
    for result in results:
        if isinstance(result, list):
            all_items.extend(result)
        elif isinstance(result, Exception):
            logger.error(f"Feed fetch error: {result}")

    return all_items
