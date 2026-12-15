def _discover_plugins():
    from importlib import import_module
    from pathlib import Path

    plugins = []
    for path in sorted(Path(__file__).parent.glob("*.py")):
        if path.stem.startswith("_"):
            continue
        module = import_module(f".{path.stem}", __package__)
        required_callables = ("load", "filter", "run")
        if not hasattr(module, "enabled") or any(
            not callable(getattr(module, name, None)) for name in required_callables
        ):
            raise RuntimeError(f"Invalid inline plugin: {module.__name__}")
        plugins.append(module)
    return plugins


__all__ = _discover_plugins()
del _discover_plugins
