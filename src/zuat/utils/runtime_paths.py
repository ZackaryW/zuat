"""Validate plugin installation roots reported by native adapters."""

from pathlib import Path


def installed_root(value: object) -> Path | None:
    if not isinstance(value, (str, Path)):
        return None
    path = Path(value)
    if not path.is_absolute() or not path.is_dir():
        return None
    return path.resolve()
