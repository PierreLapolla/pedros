from __future__ import annotations

import inspect
from types import TracebackType
from typing import Any, Callable

from pedros.logger import get_logger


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


def log_from(
    func: Callable[..., Any] | None,
    level: int | None,
    message: Callable[[], str],
    *,
    exc_info: tuple[type[BaseException], BaseException, TracebackType | None]
    | None = None,
    stacklevel: int = 2,
) -> None:
    """
    Log through the pedros logger, located at ``func``'s definition.

    ``message`` is only called when ``level`` is enabled. Without Python source to
    point to, the location is the frame selected by ``stacklevel``.
    """
    if level is None:
        return
    logger = get_logger()
    if not logger.isEnabledFor(level):
        return

    code = getattr(inspect.unwrap(func), "__code__", None) if func else None
    if code is None:
        logger.log(level, message(), exc_info=exc_info, stacklevel=stacklevel)
        return

    logger.handle(
        logger.makeRecord(
            logger.name,
            level,
            code.co_filename,
            code.co_firstlineno,
            message(),
            (),
            exc_info,
            func=code.co_name,
        )
    )
