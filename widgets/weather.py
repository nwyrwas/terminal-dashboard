import json
import os
import requests
from rich.panel import Panel
from rich.text import Text


# Weather code to description and emoji mapping
WEATHER_CODES = {
    0: ("Clear sky", "☀️"),
    1: ("Mainly clear", "🌤️"),
    2: ("Partly cloudy", "⛅"),
    3: ("Overcast", "☁️"),
    45: ("Foggy", "🌫️"),
    48: ("Icy fog", "🌫️"),
    51: ("Light drizzle", "🌧️"),
    53: ("Moderate drizzle", "🌧️"),
    55: ("Dense drizzle", "🌧️"),
    61: ("Slight rain", "🌧️"),
    63: ("Moderate rain", "🌧️"),
    65: ("Heavy rain", "🌧️"),
    71: ("Slight snow", "❄️"),
    73: ("Moderate snow", "❄️"),
    75: ("Heavy snow", "❄️"),
    80: ("Slight showers", "🌦️"),
    81: ("Moderate showers", "🌦️"),
    82: ("Violent showers", "🌦️"),
    95: ("Thunderstorm", "⛈️"),
    96: ("Thunderstorm with hail", "⛈️"),
    99: ("Thunderstorm with hail", "⛈️"),
}


def load_config() -> dict:
    """Load configuration from config.json."""
    config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config.json")
    try:
        with open(config_path, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def get_weather_data(lat: float, lon: float) -> dict | None:
    """Fetch weather data from Open-Meteo API."""
    try:
        url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={lat}&longitude={lon}"
            f"&current=temperature_2m,weather_code,wind_speed_10m,relative_humidity_2m"
            f"&daily=temperature_2m_max,temperature_2m_min,weather_code"
            f"&temperature_unit=fahrenheit"
            f"&wind_speed_unit=mph"
            f"&timezone=auto"
            f"&forecast_days=3"
        )
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200:
            return resp.json()
    except requests.RequestException:
        pass
    return None


def get_weather_panel() -> Panel:
    """Generate weather panel with current conditions and forecast."""
    content = Text()

    config = load_config()
    weather_config = config.get("weather", {})

    lat = weather_config.get("latitude")
    lon = weather_config.get("longitude")
    city = weather_config.get("city", "Unknown")

    if not lat or not lon:
        content.append("Location not configured\n", style="red italic")
        content.append("Edit config.json to set your location", style="dim")
        return Panel(content, title="[bold]Weather[/]", border_style="yellow")

    weather = get_weather_data(lat, lon)

    if not weather:
        content.append("Could not fetch weather data", style="red italic")
        return Panel(content, title="[bold]Weather[/]", border_style="yellow")

    current = weather.get("current", {})
    daily = weather.get("daily", {})

    # Current conditions
    temp = current.get("temperature_2m", "?")
    code = current.get("weather_code", 0)
    wind = current.get("wind_speed_10m", "?")
    humidity = current.get("relative_humidity_2m", "?")

    desc, emoji = WEATHER_CODES.get(code, ("Unknown", "❓"))

    content.append(f"{city}\n", style="cyan bold")
    content.append(f"\n{emoji} ", style="")
    content.append(f"{temp}°F ", style="green bold")
    content.append(f"- {desc}\n", style="white")
    content.append(f"   Wind: {wind} mph  ", style="dim")
    content.append(f"Humidity: {humidity}%\n", style="dim")

    # 3-day forecast
    content.append("\nForecast:\n", style="cyan")

    days = daily.get("time", [])[:3]
    highs = daily.get("temperature_2m_max", [])[:3]
    lows = daily.get("temperature_2m_min", [])[:3]
    codes = daily.get("weather_code", [])[:3]

    for i, day in enumerate(days):
        day_name = day[5:]  # MM-DD format
        high = highs[i] if i < len(highs) else "?"
        low = lows[i] if i < len(lows) else "?"
        day_code = codes[i] if i < len(codes) else 0
        _, day_emoji = WEATHER_CODES.get(day_code, ("", "❓"))

        content.append(f"  {day_name}: ", style="dim")
        content.append(f"{day_emoji} ")
        content.append(f"{high:.0f}°", style="red")
        content.append("/")
        content.append(f"{low:.0f}°\n", style="blue")

    return Panel(content, title="[bold]Weather[/]", border_style="yellow")
