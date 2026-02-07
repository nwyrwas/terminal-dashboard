import psutil
from rich.panel import Panel
from rich.table import Table


def get_size(bytes_val):
    """Convert bytes to human readable format."""
    for unit in ["B", "KB", "MB", "GB"]:
        if bytes_val < 1024:
            return f"{bytes_val:.0f}{unit}"
        bytes_val /= 1024
    return f"{bytes_val:.0f}TB"


def get_processes_panel() -> Panel:
    """Generate top processes panel sorted by CPU and memory usage."""
    # Get all processes with their CPU and memory info
    processes = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info']):
        try:
            info = proc.info
            if info['cpu_percent'] is not None and info['memory_info'] is not None:
                processes.append({
                    'pid': info['pid'],
                    'name': info['name'][:20],  # Truncate long names
                    'cpu': info['cpu_percent'],
                    'mem': info['memory_info'].rss
                })
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass

    # Sort by CPU usage (descending)
    processes.sort(key=lambda x: x['cpu'], reverse=True)
    top_processes = processes[:8]  # Show top 8

    # Create table
    table = Table(show_header=True, header_style="bold cyan", box=None, padding=(0, 1))
    table.add_column("PID", style="dim", width=6, justify="right")
    table.add_column("Process", width=18)
    table.add_column("CPU%", width=6, justify="right")
    table.add_column("MEM", width=7, justify="right")

    for proc in top_processes:
        cpu_val = proc['cpu']
        cpu_style = "green" if cpu_val < 30 else "yellow" if cpu_val < 70 else "red"

        table.add_row(
            str(proc['pid']),
            proc['name'],
            f"[{cpu_style}]{cpu_val:.1f}[/]",
            get_size(proc['mem'])
        )

    return Panel(table, title="[bold]Top Processes[/]", border_style="red")
