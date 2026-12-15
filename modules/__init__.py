def _discover_plugins():
    from importlib import import_module
    from pathlib import Path

    plugins = []
    for path in sorted(Path(__file__).parent.glob("*.py")):
        if path.stem.startswith("_"):
            continue
        module = import_module(f".{path.stem}", __package__)
        if not hasattr(module, "enabled") or not callable(getattr(module, "load", None)):
            raise RuntimeError(f"Invalid module plugin: {module.__name__}")
        if not isinstance(getattr(module, "handlers", None), (list, tuple)):
            raise RuntimeError(f"Invalid module handlers: {module.__name__}")
        plugins.append(module)
    return plugins


__all__ = _discover_plugins()
del _discover_plugins
