import psutil
from rich.panel import Panel
from rich.text import Text


def get_size(bytes_val):
    """Convert bytes to human readable format."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if bytes_val < 1024:
            return f"{bytes_val:.1f} {unit}"
        bytes_val /= 1024
    return f"{bytes_val:.1f} PB"


# Store previous values for speed calculation
_prev_bytes = {"sent": 0, "recv": 0}


def get_network_panel() -> Panel:
    """Generate network stats panel with speeds and connections."""
    content = Text()

    # Network I/O stats
    net_io = psutil.net_io_counters()
    bytes_sent = net_io.bytes_sent
    bytes_recv = net_io.bytes_recv

    # Calculate speeds (bytes per second since last check)
    sent_speed = bytes_sent - _prev_bytes["sent"] if _prev_bytes["sent"] > 0 else 0
    recv_speed = bytes_recv - _prev_bytes["recv"] if _prev_bytes["recv"] > 0 else 0

    _prev_bytes["sent"] = bytes_sent
    _prev_bytes["recv"] = bytes_recv

    content.append("Upload:   ", style="cyan")
    content.append(f"↑ {get_size(sent_speed)}/s\n", style="red")
    content.append("Download: ", style="cyan")
    content.append(f"↓ {get_size(recv_speed)}/s\n\n", style="green")

    # Total transferred
    content.append("Total Sent: ", style="dim")
    content.append(f"{get_size(bytes_sent)}\n", style="white")
    content.append("Total Recv: ", style="dim")
    content.append(f"{get_size(bytes_recv)}\n\n", style="white")

    # Active connections count
    try:
        connections = psutil.net_connections(kind="inet")
        established = sum(1 for c in connections if c.status == "ESTABLISHED")
        listening = sum(1 for c in connections if c.status == "LISTEN")

        content.append("Connections: ", style="cyan")
        content.append(f"{established} active", style="green")
        content.append(", ", style="dim")
        content.append(f"{listening} listening", style="yellow")
    except (psutil.AccessDenied, PermissionError):
        content.append("Connections: ", style="cyan")
        content.append("Access denied", style="dim italic")

    return Panel(content, title="[bold]Network[/]", border_style="cyan")
