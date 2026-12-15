from typing import Protocol, cast

from telegram import InlineQueryResultArticle
from telegram._inline.inlinequery import InlineQuery


class InlinePlugin(Protocol):
    __name__: str
    enabled: bool

    def load(self) -> None: ...

    def filter(self, arg: str) -> bool: ...

    def run(
        self, querybody: InlineQuery, context: object
    ) -> InlineQueryResultArticle | list[InlineQueryResultArticle] | None: ...


def _discover_plugins() -> list[InlinePlugin]:
    from importlib import import_module
    from pathlib import Path

    plugins: list[InlinePlugin] = []
    for path in sorted(Path(__file__).parent.glob("*.py")):
        if path.stem.startswith("_"):
            continue
        module = import_module(f".{path.stem}", __package__)
        required_callables = ("load", "filter", "run")
        if not hasattr(module, "enabled") or any(
            not callable(getattr(module, name, None)) for name in required_callables
        ):
            raise RuntimeError(f"Invalid inline plugin: {module.__name__}")
        plugins.append(cast(InlinePlugin, cast(object, module)))
    return plugins


plugins = _discover_plugins()
del _discover_plugins
