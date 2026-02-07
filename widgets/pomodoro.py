import json
import os
import time
from rich.panel import Panel
from rich.text import Text


def get_pomodoro_file_path() -> str:
    """Get path to pomodoro state file."""
    return os.path.join(os.path.dirname(os.path.dirname(__file__)), "pomodoro.json")


def load_state() -> dict:
    """Load pomodoro state from file."""
    try:
        with open(get_pomodoro_file_path(), "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {
            "running": False,
            "mode": "work",  # "work" or "break"
            "start_time": 0,
            "duration": 25 * 60,  # 25 minutes in seconds
            "sessions_completed": 0,
            "work_duration": 25,  # minutes
            "break_duration": 5,  # minutes
        }


def save_state(state: dict) -> None:
    """Save pomodoro state to file."""
    with open(get_pomodoro_file_path(), "w") as f:
        json.dump(state, f, indent=2)


def start_timer(mode: str = "work") -> None:
    """Start the pomodoro timer."""
    state = load_state()
    duration = state["work_duration"] if mode == "work" else state["break_duration"]
    state["running"] = True
    state["mode"] = mode
    state["start_time"] = time.time()
    state["duration"] = duration * 60
    save_state(state)


def stop_timer() -> None:
    """Stop the pomodoro timer."""
    state = load_state()
    state["running"] = False
    save_state(state)


def complete_session() -> None:
    """Mark a work session as complete."""
    state = load_state()
    if state["mode"] == "work":
        state["sessions_completed"] += 1
    state["running"] = False
    save_state(state)


def reset_sessions() -> None:
    """Reset session counter."""
    state = load_state()
    state["sessions_completed"] = 0
    save_state(state)


def format_time(seconds: int) -> str:
    """Format seconds as MM:SS."""
    mins = int(seconds) // 60
    secs = int(seconds) % 60
    return f"{mins:02d}:{secs:02d}"


def get_pomodoro_panel() -> Panel:
    """Generate pomodoro timer panel."""
    content = Text()
    state = load_state()

    sessions = state.get("sessions_completed", 0)

    # Session indicator (tomatoes)
    content.append("Sessions: ", style="cyan")
    if sessions > 0:
        tomatoes = "🍅 " * min(sessions, 8)
        content.append(f"{tomatoes}", style="")
        if sessions > 8:
            content.append(f"+{sessions - 8}", style="dim")
    else:
        content.append("None yet", style="dim")
    content.append("\n\n")

    if state.get("running", False):
        elapsed = time.time() - state.get("start_time", 0)
        remaining = max(0, state.get("duration", 0) - elapsed)

        mode = state.get("mode", "work")

        if remaining <= 0:
            # Timer finished
            if mode == "work":
                content.append("🎉 Work session complete!\n", style="green bold")
                content.append("Time for a break\n", style="dim")
            else:
                content.append("☕ Break over!\n", style="yellow bold")
                content.append("Ready to focus\n", style="dim")
            complete_session()
        else:
            # Timer running
            if mode == "work":
                content.append("🔴 FOCUSING\n", style="red bold")
            else:
                content.append("🟢 BREAK\n", style="green bold")

            time_str = format_time(remaining)
            content.append(f"\n  {time_str}\n", style="white bold")

            # Progress bar
            total = state.get("duration", 1)
            progress = (total - remaining) / total * 100
            bar_width = 20
            filled = int(bar_width * progress / 100)
            bar = "█" * filled + "░" * (bar_width - filled)
            color = "red" if mode == "work" else "green"
            content.append(f"\n  [{color}]{bar}[/]")
    else:
        # Timer not running
        content.append("⏸️  Ready\n\n", style="dim")
        work_mins = state.get("work_duration", 25)
        break_mins = state.get("break_duration", 5)
        content.append(f"Work: {work_mins}min | Break: {break_mins}min\n\n", style="dim")
        content.append("[p] Start  [r] Reset", style="cyan")

    return Panel(content, title="[bold]Pomodoro[/]", border_style="red")
