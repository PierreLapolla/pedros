from __future__ import annotations

import contextlib
from datetime import timedelta
from time import perf_counter
from typing import (
    Any,
    Callable,
    ContextManager,
    Generator,
    ParamSpec,
    TypeVar,
    overload,
)

from pedros.decorators._utils import log_from
from pedros.decorators.decorate import Call, decorate
from pedros.logger import normalize_log_level

__all__ = ["timed"]

P = ParamSpec("P")
R = TypeVar("R")


def _format_time(seconds: float) -> str:
    """
    Formats a given time duration in seconds into a human-readable string with
    appropriate units such as nanoseconds, microseconds, milliseconds,
    seconds, minutes, or hours.

    The format is selected based on the magnitude of the given seconds:
    - Less than a microsecond: formatted as nanoseconds.
    - Less than a millisecond: formatted as microseconds.
    - Less than a second: formatted as milliseconds.
    - Between a second and one minute: formatted as seconds.
    - Greater than or equal to one minute: formatted as hh:mm:ss.

    :param seconds: The time duration in seconds to be formatted.
    :type seconds: float
    :return: A human-readable string representing the time duration.
    :rtype: str
    """
    if seconds < 1e-6:
        return f"{seconds * 1e9:.2f} ns"
    if seconds < 1e-3:
        return f"{seconds * 1e6:.2f} µs"
    if seconds < 1:
        return f"{seconds * 1e3:.2f} ms"
    if seconds < 60:
        return f"{seconds:.2f} s"
    total_seconds = int(timedelta(seconds=seconds).total_seconds())
    hours, remainder = divmod(total_seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def _timer(
    name: str, level: int | None, func: Callable[..., Any] | None = None
) -> Generator[None, None, None]:
    start_time = perf_counter()
    try:
        yield
    finally:
        elapsed = perf_counter() - start_time
        log_from(
            func,
            level,
            lambda: f"{name} took {_format_time(elapsed)} to execute.",
            stacklevel=4,  # log_from, _timer, contextlib, then the with block
        )


@overload
def timed(func: str, *, log_level: str | None = "DEBUG") -> ContextManager[None]: ...


@overload
def timed(func: Callable[P, R]) -> Callable[P, R]: ...


@overload
def timed(
    *, log_level: str | None = "DEBUG"
) -> Callable[[Callable[P, R]], Callable[P, R]]: ...


def timed(
    func: Callable[P, Any] | str | None = None,
    *,
    log_level: str | None = "DEBUG",
) -> Any:
    """
    Measure and log the execution time of a function, method, or block of code. It can
    decorate both synchronous and asynchronous functions, or be used as a context
    manager by passing a name: ``with timed("load"):``.

    :param func: The function to be decorated, or the name to log for a block of code.
        If not provided, the decorator can be used with additional configuration
        through keyword arguments.
    :param log_level: The logging level to use for reporting execution time. Defaults to
        "DEBUG". If set to "NONE" (case insensitive), no logging will occur.
    :return: The decorated function, or a context manager if a name was given.
    :raises TypeError: If the function is a sync or async generator function.
    """
    level = normalize_log_level(log_level)

    if isinstance(func, str):
        return contextlib.contextmanager(_timer)(func, level)

    def around(call: Call) -> Generator[None, None, None]:
        return _timer(call.name, level, call.func)

    return decorate(func, around)
