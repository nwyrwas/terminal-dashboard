import json
import os
import subprocess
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


def run_git_command(args: list[str], cwd: str | None = None) -> str | None:
    """Run a git command and return output or None if it fails."""
    try:
        result = subprocess.run(
            ["git"] + args,
            capture_output=True,
            text=True,
            timeout=5,
            cwd=cwd,
        )
        if result.returncode == 0:
            return result.stdout.strip()
        return None
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return None


def get_git_panel() -> Panel:
    """Generate git activity panel with branch, status, and recent commits."""
    content = Text()

    # Check for configured repo path
    config = load_config()
    repo_path = config.get("git", {}).get("repo_path", "")

    if repo_path and os.path.isdir(repo_path):
        cwd = repo_path
    else:
        cwd = None

    # Check if we're in a git repo
    branch = run_git_command(["rev-parse", "--abbrev-ref", "HEAD"], cwd=cwd)

    if not branch:
        content.append("Not in a git repository\n\n", style="dim italic")
        content.append("Set a repo path in config.json\n", style="dim")
        content.append("or run from a git directory", style="dim")
        return Panel(content, title="[bold]Git Activity[/]", border_style="magenta")

    # Show repo name if using configured path
    if cwd:
        repo_name = os.path.basename(cwd)
        content.append(f"Repo: ", style="cyan")
        content.append(f"{repo_name}\n", style="white")

    # Branch name
    content.append("Branch: ", style="cyan")
    content.append(f"{branch}\n", style="green bold")

    # Status summary
    status = run_git_command(["status", "--porcelain"], cwd=cwd)
    if status:
        lines = status.split("\n")
        modified = sum(1 for l in lines if l.startswith(" M") or l.startswith("M "))
        added = sum(1 for l in lines if l.startswith("A ") or l.startswith("??"))
        deleted = sum(1 for l in lines if l.startswith(" D") or l.startswith("D "))

        content.append("Status: ", style="cyan")
        if modified:
            content.append(f"{modified} modified ", style="yellow")
        if added:
            content.append(f"{added} added ", style="green")
        if deleted:
            content.append(f"{deleted} deleted", style="red")
        content.append("\n")
    else:
        content.append("Status: ", style="cyan")
        content.append("Clean\n", style="green")

    # Recent commits
    content.append("\n")
    content.append("Recent Commits:\n", style="cyan")

    log = run_git_command([
        "log",
        "--oneline",
        "--no-decorate",
        "-5",
        "--format=%h %s"
    ], cwd=cwd)

    if log:
        for line in log.split("\n")[:5]:
            if line:
                parts = line.split(" ", 1)
                if len(parts) == 2:
                    sha, msg = parts
                    content.append(f"  {sha} ", style="yellow dim")
                    # Truncate message if too long
                    msg = msg[:40] + "..." if len(msg) > 40 else msg
                    content.append(f"{msg}\n", style="white")
    else:
        content.append("  No commits yet\n", style="dim")

    return Panel(content, title="[bold]Git Activity[/]", border_style="magenta")
