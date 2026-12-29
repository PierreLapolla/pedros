from __future__ import annotations

import inspect
from typing import Any, Callable


def callable_name(func: Callable[..., Any]) -> str:
    """Return a loggable name, including for callables without ``__name__``."""
    return getattr(func, "__name__", type(func).__name__)


def reject_generators(func: Callable[..., Any]) -> None:
    """
    Raise ``TypeError`` for sync and async generator functions.

    Calling one returns before its body runs, so a decorator around the call
    would time, trace, or catch nothing.
    """
    target = getattr(func, "__func__", func)  # unwrap classmethod/staticmethod
    if inspect.isgeneratorfunction(target) or inspect.isasyncgenfunction(target):
        raise TypeError(
            "pedros decorators do not support generator functions: "
            f"'{callable_name(target)}'"
        )
