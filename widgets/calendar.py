from datetime import datetime
from rich.panel import Panel
from rich.text import Text
import calendar


def get_calendar_panel() -> Panel:
    """Generate calendar panel with current time and date."""
    content = Text()
    now = datetime.now()

    # Current time (large)
    time_str = now.strftime("%I:%M:%S %p")
    content.append(f"{time_str}\n", style="green bold")

    # Full date
    date_str = now.strftime("%A, %B %d, %Y")
    content.append(f"{date_str}\n\n", style="cyan")

    # Week number and day of year
    week_num = now.isocalendar()[1]
    day_of_year = now.timetuple().tm_yday
    days_in_year = 366 if calendar.isleap(now.year) else 365

    content.append(f"Week {week_num} ", style="dim")
    content.append(f"• Day {day_of_year}/{days_in_year}\n\n", style="dim")

    # Mini calendar for current month
    cal = calendar.TextCalendar()
    month_cal = cal.formatmonth(now.year, now.month, w=2, l=1)
    lines = month_cal.split("\n")

    for line in lines:
        if line.strip():
            # Highlight current day
            day_str = str(now.day)
            if f" {day_str} " in line or line.endswith(f" {day_str}") or line.startswith(f"{day_str} "):
                # Simple highlight - make the whole line slightly different
                parts = line.split(day_str)
                if len(parts) >= 2:
                    content.append(parts[0], style="dim")
                    content.append(day_str, style="green bold reverse")
                    content.append(day_str.join(parts[1:]), style="dim")
                    content.append("\n")
                else:
                    content.append(f"{line}\n", style="dim")
            else:
                content.append(f"{line}\n", style="dim")

    return Panel(content, title="[bold]Calendar[/]", border_style="green")
