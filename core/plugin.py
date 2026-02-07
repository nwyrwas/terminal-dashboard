"""Plugin system for extensible widgets."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Callable, Optional, Type
import asyncio
import logging

from rich.panel import Panel
from rich.text import Text

from .config import get_config

logger = logging.getLogger(__name__)


@dataclass
class WidgetMetadata:
    """Metadata for a widget."""

    name: str
    description: str
    author: str = "System"
    version: str = "1.0.0"
    refresh_interval: float = 1.0  # seconds
    cacheable: bool = False
    cache_duration: float = 300.0  # seconds
    requires_network: bool = False
    configurable: bool = False


class Widget(ABC):
    """Base class for all dashboard widgets."""

    metadata: WidgetMetadata

    def __init__(self) -> None:
        self._cache: Optional[Panel] = None
        self._cache_time: float = 0
        self._config = get_config()

    @abstractmethod
    def render(self) -> Panel:
        """Render the widget content. Must be implemented by subclasses."""
        pass

    async def render_async(self) -> Panel:
        """Async version of render for network-bound widgets."""
        return self.render()

    def get_panel(self) -> Panel:
        """Get widget panel, using cache if available."""
        import time

        if self.metadata.cacheable:
            now = time.time()
            if self._cache and (now - self._cache_time) < self.metadata.cache_duration:
                return self._cache

            self._cache = self.render()
            self._cache_time = now
            return self._cache

        return self.render()

    async def get_panel_async(self) -> Panel:
        """Async version of get_panel."""
        import time

        if self.metadata.cacheable:
            now = time.time()
            if self._cache and (now - self._cache_time) < self.metadata.cache_duration:
                return self._cache

            self._cache = await self.render_async()
            self._cache_time = now
            return self._cache

        return await self.render_async()

    def invalidate_cache(self) -> None:
        """Force cache invalidation."""
        self._cache = None
        self._cache_time = 0

    def get_settings_schema(self) -> Optional[dict]:
        """Return settings schema for configurable widgets."""
        return None

    def apply_settings(self, settings: dict) -> None:
        """Apply settings to the widget."""
        pass

    def on_mount(self) -> None:
        """Called when widget is mounted to the dashboard."""
        pass

    def on_unmount(self) -> None:
        """Called when widget is removed from the dashboard."""
        pass


class WidgetRegistry:
    """Registry for discovering and managing widgets."""

    def __init__(self) -> None:
        self._widgets: dict[str, Type[Widget]] = {}
        self._instances: dict[str, Widget] = {}

    def register(
        self,
        name: Optional[str] = None,
    ) -> Callable[[Type[Widget]], Type[Widget]]:
        """Decorator to register a widget class."""

        def decorator(cls: Type[Widget]) -> Type[Widget]:
            widget_name = name or cls.__name__
            if widget_name in self._widgets:
                logger.warning(f"Widget '{widget_name}' already registered, overwriting")
            self._widgets[widget_name] = cls
            logger.debug(f"Registered widget: {widget_name}")
            return cls

        return decorator

    def get_widget_class(self, name: str) -> Optional[Type[Widget]]:
        """Get a widget class by name."""
        return self._widgets.get(name)

    def get_widget_instance(self, name: str) -> Optional[Widget]:
        """Get or create a widget instance by name."""
        if name not in self._instances:
            cls = self._widgets.get(name)
            if cls:
                self._instances[name] = cls()
        return self._instances.get(name)

    def list_widgets(self) -> list[str]:
        """List all registered widget names."""
        return list(self._widgets.keys())

    def get_all_metadata(self) -> dict[str, WidgetMetadata]:
        """Get metadata for all registered widgets."""
        result = {}
        for name, cls in self._widgets.items():
            if hasattr(cls, "metadata"):
                result[name] = cls.metadata
        return result

    async def render_all_async(self) -> dict[str, Panel]:
        """Render all widgets asynchronously."""
        tasks = {}
        for name in self._widgets:
            instance = self.get_widget_instance(name)
            if instance:
                if instance.metadata.requires_network:
                    tasks[name] = instance.get_panel_async()
                else:
                    tasks[name] = asyncio.coroutine(lambda i=instance: i.get_panel())()

        if not tasks:
            return {}

        results = await asyncio.gather(*tasks.values(), return_exceptions=True)

        panels = {}
        for (name, _), result in zip(tasks.items(), results):
            if isinstance(result, Exception):
                logger.error(f"Widget {name} render error: {result}")
                panels[name] = Panel(
                    Text(f"Error: {result}", style="red"),
                    title=f"[bold]{name}[/]",
                    border_style="red",
                )
            else:
                panels[name] = result

        return panels


# Global widget registry
widget_registry = WidgetRegistry()
