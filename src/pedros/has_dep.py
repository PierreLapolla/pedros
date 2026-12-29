from __future__ import annotations

from importlib.util import find_spec

__all__ = ["has_dep"]


def has_dep(name: str) -> bool:
    """
    Check if a module can be found by Python's import system.

    :param name: The import name of the module to check, dotted names included.
    :return: True if the module is available, False otherwise.
    """
    try:
        return find_spec(name) is not None
    except ModuleNotFoundError:  # parent package of a dotted name is missing
        return False
