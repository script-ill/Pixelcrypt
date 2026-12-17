"""Method registry with automatic plugin discovery."""
from __future__ import annotations

import importlib
import inspect
import logging
import pkgutil

from pixelcrypt.constants import MediaType
from pixelcrypt.exceptions import MethodNotFoundError
from pixelcrypt.methods.base import StegoMethod

REGISTRY: dict[str, StegoMethod] = {}


def register_method(cls) -> type:
    if not inspect.isclass(cls) or not issubclass(cls, StegoMethod):
        raise TypeError(f"@register_method expects a StegoMethod subclass, got {cls!r}")
    if not cls.name:
        raise ValueError(f"{cls.__name__} must define a non-empty .name")
    REGISTRY[cls.name] = cls()
    return cls


def get_method(name: str) -> StegoMethod:
    try:
        return REGISTRY[name]
    except KeyError:
        known = ", ".join(sorted(REGISTRY)) or "<none>"
        raise MethodNotFoundError(
            f"Unknown method {name!r}. Available: {known}") from None


def methods_for(path: str) -> list[str]:
    from pathlib import Path
    ext = Path(path).suffix.lower()
    return sorted(m.name for m in REGISTRY.values() if ext in m.extensions)


def methods_by_media(media: MediaType) -> list[str]:
    return sorted(m.name for m in REGISTRY.values() if m.media == media)


def discover_plugins() -> int:
    import pixelcrypt.methods as pkg
    before = len(REGISTRY)
    for mod_info in pkgutil.walk_packages(pkg.__path__, prefix=f"{pkg.__name__}."):
        if mod_info.name.endswith(".base"):
            continue
        try:
            importlib.import_module(mod_info.name)
        except Exception as e:
            logging.getLogger("pixelcrypt").warning(
                "Plugin %s failed to load: %s", mod_info.name, e)
    return len(REGISTRY) - before


discover_plugins()

__all__ = [
    "REGISTRY",
    "StegoMethod",
    "discover_plugins",
    "get_method",
    "methods_by_media",
    "methods_for",
    "register_method",
]