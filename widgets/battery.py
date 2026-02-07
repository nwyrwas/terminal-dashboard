import psutil
from rich.panel import Panel
from rich.text import Text


def create_bar(percentage: float, width: int = 20) -> str:
    """Create a simple progress bar string."""
    filled = int(width * percentage / 100)
    empty = width - filled
    bar = "█" * filled + "░" * empty
    return bar


def get_battery_panel() -> Panel:
    """Generate battery status panel."""
    content = Text()

    battery = psutil.sensors_battery()

    if battery is None:
        content.append("No battery detected\n", style="dim italic")
        content.append("(Desktop or unavailable)", style="dim")
        return Panel(content, title="[bold]Battery[/]", border_style="green")

    percent = battery.percent
    plugged = battery.power_plugged
    secs_left = battery.secsleft

    # Battery icon based on level
    if percent >= 80:
        icon = "🔋"
        color = "green"
    elif percent >= 50:
        icon = "🔋"
        color = "green"
    elif percent >= 20:
        icon = "🪫"
        color = "yellow"
    else:
        icon = "🪫"
        color = "red"

    # Charging status
    if plugged:
        status = "⚡ Charging"
        status_color = "cyan"
    else:
        status = "🔌 On Battery"
        status_color = "white"

    content.append(f"{icon} ", style="")
    content.append(f"{percent:.0f}%\n", style=f"{color} bold")

    bar = create_bar(percent)
    content.append(f"[{color}]{bar}[/]\n\n")

    content.append(f"{status}\n", style=status_color)

    # Time remaining
    if secs_left > 0 and not plugged:
        hours = secs_left // 3600
        mins = (secs_left % 3600) // 60
        if hours > 0:
            content.append(f"Time left: {hours}h {mins}m", style="dim")
        else:
            content.append(f"Time left: {mins}m", style="dim")
    elif plugged and percent < 100:
        content.append("Charging...", style="dim")
    elif percent == 100:
        content.append("Fully charged", style="green dim")

    return Panel(content, title="[bold]Battery[/]", border_style="green")
