import json
import os
import time
import xml.etree.ElementTree as ET
import requests
from rich.panel import Panel
from rich.text import Text


def load_config() -> dict:
    """Load configuration from config.json."""
    config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config.json")
    try:
        with open(config_path, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def fetch_rss_feed(url: str, limit: int = 5) -> list[dict]:
    """Fetch and parse an RSS feed, returning list of items with links."""
    items = []
    try:
        resp = requests.get(url, timeout=10)
        if resp.status_code == 200:
            root = ET.fromstring(resp.content)

            # Handle RSS format
            for item in root.findall(".//item")[:limit]:
                title = item.find("title")
                link = item.find("link")
                if title is not None and title.text:
                    items.append({
                        "title": title.text.strip(),
                        "link": link.text.strip() if link is not None and link.text else ""
                    })

            # Handle Atom format (if no RSS items found)
            if not items:
                ns = {"atom": "http://www.w3.org/2005/Atom"}
                for entry in root.findall(".//atom:entry", ns)[:limit]:
                    title = entry.find("atom:title", ns)
                    link = entry.find("atom:link", ns)
                    link_href = link.get("href") if link is not None else ""
                    if title is not None and title.text:
                        items.append({
                            "title": title.text.strip(),
                            "link": link_href
                        })

    except (requests.RequestException, ET.ParseError):
        pass

    return items


# Cache for RSS feeds (refresh every 10 minutes)
_feed_cache = {"data": {}, "time": 0}


def get_news_items() -> list[dict]:
    """Get news items with titles and links for interactive display."""
    config = load_config()
    feeds = config.get("rss_feeds", [])
    all_items = []

    current_time = time.time()

    # Refresh cache every 10 minutes
    if current_time - _feed_cache["time"] > 600:
        _feed_cache["data"] = {}
        _feed_cache["time"] = current_time

    for feed in feeds[:2]:
        name = feed.get("name", "Feed")
        url = feed.get("url", "")

        if url in _feed_cache["data"]:
            items = _feed_cache["data"][url]
        else:
            items = fetch_rss_feed(url, limit=4)
            _feed_cache["data"][url] = items

        for item in items[:4]:
            all_items.append({
                "source": name,
                "title": item["title"],
                "link": item.get("link", "")
            })

    return all_items


def get_news_panel() -> Panel:
    """Generate news panel with RSS feed headlines and clickable links."""
    content = Text()
    config = load_config()
    feeds = config.get("rss_feeds", [])

    if not feeds:
        content.append("No RSS feeds configured\n", style="dim italic")
        content.append("Add feeds to config.json", style="dim")
        return Panel(content, title="[bold]News[/]", border_style="white")

    current_time = time.time()

    # Refresh cache every 10 minutes
    if current_time - _feed_cache["time"] > 600:
        _feed_cache["data"] = {}
        _feed_cache["time"] = current_time

    for i, feed in enumerate(feeds[:2]):
        name = feed.get("name", "Feed")
        url = feed.get("url", "")

        content.append(f"{name}\n", style="cyan bold")

        if url in _feed_cache["data"]:
            items = _feed_cache["data"][url]
        else:
            items = fetch_rss_feed(url, limit=4)
            _feed_cache["data"][url] = items

        if items:
            for item in items[:4]:
                title = item["title"]
                link = item.get("link", "")
                # Truncate long titles
                if len(title) > 42:
                    title = title[:39] + "..."

                content.append("  • ")
                if link:
                    # Create clickable hyperlink
                    content.append(title, style=f"link {link}")
                else:
                    content.append(title, style="white")
                content.append("\n")
        else:
            content.append("  Could not load feed\n", style="dim italic")

        if i < len(feeds) - 1:
            content.append("\n")

    return Panel(content, title="[bold]News (click to open)[/]", border_style="white")
