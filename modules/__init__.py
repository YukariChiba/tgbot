from collections.abc import Sequence
from typing import Protocol, cast

from telegram import Update
from telegram.ext import BaseHandler, ContextTypes


class ModulePlugin(Protocol):
    __name__: str
    enabled: bool
    handlers: Sequence[BaseHandler[Update, ContextTypes.DEFAULT_TYPE, object]]

    def load(self) -> None: ...


def _discover_plugins() -> list[ModulePlugin]:
    from importlib import import_module
    from pathlib import Path

    plugins: list[ModulePlugin] = []
    for path in sorted(Path(__file__).parent.glob("*.py")):
        if path.stem.startswith("_"):
            continue
        module = import_module(f".{path.stem}", __package__)
        if not hasattr(module, "enabled") or not callable(getattr(module, "load", None)):
            raise RuntimeError(f"Invalid module plugin: {module.__name__}")
        if not isinstance(getattr(module, "handlers", None), (list, tuple)):
            raise RuntimeError(f"Invalid module handlers: {module.__name__}")
        plugins.append(cast(ModulePlugin, cast(object, module)))
    return plugins


plugins = _discover_plugins()
del _discover_plugins
