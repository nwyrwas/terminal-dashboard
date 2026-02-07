# Terminal Dashboard

A powerful, interactive terminal dashboard built with Python. Monitor your system, manage tasks, track focus sessions, and stay updated with news—all from your terminal.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Tests](https://img.shields.io/badge/Tests-36%20passing-brightgreen.svg)

## Features

- **System Monitoring** - Real-time CPU, memory, and disk usage with color-coded progress bars
- **Network Stats** - Upload/download speeds, total data transferred, active connections
- **Process Viewer** - Top processes sorted by CPU usage
- **Battery Status** - Battery percentage, charging status, time remaining
- **Git Integration** - Current branch, file status, recent commits for any repository
- **Weather** - Current conditions and 3-day forecast for your location
- **Calendar** - Current time, date, and mini calendar with today highlighted
- **News/RSS** - Headlines from configurable RSS feeds with clickable links
- **Todo List** - Interactive task management with keyboard controls
- **Pomodoro Timer** - Focus timer with work/break intervals and session tracking
- **In-App Settings** - Configure everything without editing files

## Installation

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- A terminal that supports Unicode and 256 colors (iTerm2, Windows Terminal, most Linux terminals)

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/terminal-dashboard.git
   cd terminal-dashboard
   ```

2. **Create a virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the dashboard**
   ```bash
   python dashboard.py
   ```

## Usage

### Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `p` | Start/Stop Pomodoro timer |
| `r` | Reset Pomodoro sessions |
| `a` | Add new todo item |
| `d` | Delete selected todo |
| `Space` | Toggle todo complete/incomplete |
| `↑` / `k` | Move up in todo list |
| `↓` / `j` | Move down in todo list |
| `s` | Open settings |
| `q` | Quit dashboard |

### Recommended Terminal Size

For the best experience, use a terminal window of at least **160x35** characters. Fullscreen works best.

## Configuration

### In-App Settings

Press `s` to open the settings screen where you can configure:

- **Weather Location** - City name, latitude, and longitude
- **Pomodoro Timer** - Work duration and break duration (in minutes)
- **Git Repository** - Path to a git repository to monitor

### Configuration Files

All configuration is stored in JSON files in the project directory:

#### `config.json`
```json
{
  "weather": {
    "city": "Chicago",
    "latitude": 41.8781,
    "longitude": -87.6298,
    "units": "fahrenheit"
  },
  "git": {
    "repo_path": "/path/to/your/repo",
    "max_commits": 5
  },
  "rss_feeds": [
    {"name": "Hacker News", "url": "https://hnrss.org/frontpage?count=5", "max_items": 4},
    {"name": "BBC News", "url": "https://feeds.bbci.co.uk/news/rss.xml", "max_items": 4}
  ],
  "pomodoro": {
    "work_duration": 25,
    "break_duration": 5,
    "long_break_duration": 15,
    "sessions_before_long_break": 4
  },
  "theme": "dark",
  "refresh_interval": 1.0
}
```

#### `todos.json`
```json
[
  {"task": "Complete project documentation", "done": false, "priority": 1},
  {"task": "Review pull requests", "done": true, "priority": 0}
]
```

#### `pomodoro.json`
```json
{
  "running": false,
  "mode": "work",
  "start_time": 0,
  "duration": 1500,
  "sessions_completed": 3,
  "work_duration": 25,
  "break_duration": 5
}
```

### Finding Your Coordinates

To get your latitude and longitude for weather:
1. Go to [Google Maps](https://maps.google.com)
2. Right-click on your location
3. Click the coordinates to copy them
4. Enter them in settings or `config.json`

### Adding RSS Feeds

Edit the `rss_feeds` array in `config.json`:
```json
"rss_feeds": [
  {"name": "TechCrunch", "url": "https://techcrunch.com/feed/", "max_items": 4},
  {"name": "Reddit Programming", "url": "https://www.reddit.com/r/programming/.rss", "max_items": 4}
]
```

## Project Structure

```
terminal-dashboard/
├── dashboard.py           # Main application entry point
├── requirements.txt       # Python dependencies
├── config.json           # User configuration
├── todos.json            # Todo list data
├── pomodoro.json         # Pomodoro timer state
│
├── core/                 # Core framework
│   ├── __init__.py       # Public API exports
│   ├── models.py         # Pydantic data models
│   ├── config.py         # Configuration management
│   ├── plugin.py         # Widget base class & registry
│   ├── api.py            # Async HTTP client
│   └── settings.py       # Settings screen
│
├── widgets/              # Dashboard widgets
│   ├── __init__.py
│   ├── system.py         # CPU, memory, disk stats
│   ├── network.py        # Network statistics
│   ├── processes.py      # Top processes
│   ├── battery.py        # Battery status
│   ├── git.py            # Git repository info
│   ├── weather.py        # Weather forecast
│   ├── calendar.py       # Date and calendar
│   ├── news.py           # RSS feed reader
│   ├── todo.py           # Todo list
│   └── pomodoro.py       # Pomodoro timer
│
└── tests/                # Unit tests
    ├── __init__.py
    ├── test_models.py    # Model validation tests
    ├── test_config.py    # Configuration tests
    └── test_api.py       # API client tests
```

## Development

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=core --cov-report=html

# Run specific test file
pytest tests/test_models.py -v
```

### Code Quality

The project uses:
- **Pydantic** for data validation and type safety
- **Type hints** throughout the codebase
- **Async/await** for non-blocking API calls

### Adding a New Widget

1. Create a new file in `widgets/` (e.g., `widgets/mywidget.py`)
2. Implement a function that returns a `rich.panel.Panel`
3. Import and add it to `dashboard.py`

Example widget:
```python
from rich.panel import Panel
from rich.text import Text

def get_my_widget_panel() -> Panel:
    content = Text()
    content.append("Hello, World!", style="green bold")
    return Panel(content, title="[bold]My Widget[/]", border_style="blue")
```

### Architecture

The dashboard follows a modular architecture:

- **Models** (`core/models.py`) - Pydantic models for type-safe data validation
- **Config** (`core/config.py`) - Singleton configuration manager
- **Plugin System** (`core/plugin.py`) - Base widget class for extensibility
- **API Client** (`core/api.py`) - Async HTTP client with caching
- **Widgets** (`widgets/`) - Individual dashboard components

## Dependencies

| Package | Purpose |
|---------|---------|
| `textual` | Interactive TUI framework |
| `rich` | Terminal formatting and panels |
| `psutil` | System and process monitoring |
| `requests` | HTTP client (sync) |
| `httpx` | HTTP client (async) |
| `pydantic` | Data validation and settings |
| `pytest` | Testing framework |

## Troubleshooting

### "No battery detected"
This is normal on desktop computers. The battery widget will display a message indicating no battery is available.

### Weather shows "Location not configured"
Press `s` to open settings and enter your city name and coordinates.

### Git shows "Not in a git repository"
Either run the dashboard from within a git repository, or configure a repository path in settings.

### Terminal looks garbled
- Ensure your terminal supports Unicode and 256 colors
- Try increasing your terminal window size
- On Windows, use Windows Terminal instead of CMD

### News feeds not loading
- Check your internet connection
- Verify the RSS feed URLs are correct in `config.json`
- Some feeds may be temporarily unavailable

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built with [Textual](https://github.com/Textualize/textual) and [Rich](https://github.com/Textualize/rich)
- Weather data from [Open-Meteo](https://open-meteo.com/)
- Inspired by terminal dashboards like `htop`, `gtop`, and `wtfutil`

---

Made with Claude Code
