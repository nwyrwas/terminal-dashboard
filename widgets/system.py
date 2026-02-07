import psutil
from rich.panel import Panel
from rich.table import Table
from rich.progress import BarColumn, Progress, TextColumn


def get_size(bytes_val):
    """Convert bytes to human readable format."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if bytes_val < 1024:
            return f"{bytes_val:.1f} {unit}"
        bytes_val /= 1024
    return f"{bytes_val:.1f} PB"


def create_bar(percentage: float, width: int = 20) -> str:
    """Create a simple progress bar string."""
    filled = int(width * percentage / 100)
    empty = width - filled
    bar = "█" * filled + "░" * empty
    return bar


def get_system_panel() -> Panel:
    """Generate system stats panel with CPU, memory, and disk info."""
    table = Table(show_header=False, box=None, padding=(0, 1))
    table.add_column("Label", style="cyan", width=12)
    table.add_column("Bar", width=22)
    table.add_column("Value", style="green", justify="right", width=10)

    # CPU
    cpu_percent = psutil.cpu_percent(interval=0.1)
    cpu_bar = create_bar(cpu_percent)
    cpu_color = "green" if cpu_percent < 60 else "yellow" if cpu_percent < 85 else "red"
    table.add_row("CPU", f"[{cpu_color}]{cpu_bar}[/]", f"{cpu_percent:.1f}%")

    # Memory
    memory = psutil.virtual_memory()
    mem_bar = create_bar(memory.percent)
    mem_color = "green" if memory.percent < 60 else "yellow" if memory.percent < 85 else "red"
    mem_used = get_size(memory.used)
    mem_total = get_size(memory.total)
    table.add_row("Memory", f"[{mem_color}]{mem_bar}[/]", f"{memory.percent:.1f}%")
    table.add_row("", "", f"[dim]{mem_used}/{mem_total}[/]")

    # Disk
    disk = psutil.disk_usage("/")
    disk_bar = create_bar(disk.percent)
    disk_color = "green" if disk.percent < 60 else "yellow" if disk.percent < 85 else "red"
    disk_used = get_size(disk.used)
    disk_total = get_size(disk.total)
    table.add_row("Disk", f"[{disk_color}]{disk_bar}[/]", f"{disk.percent:.1f}%")
    table.add_row("", "", f"[dim]{disk_used}/{disk_total}[/]")

    return Panel(table, title="[bold]System Stats[/]", border_style="blue")
