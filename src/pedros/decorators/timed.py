from __future__ import annotations

import contextlib
from datetime import timedelta
import inspect
from time import perf_counter
from typing import (
    Any,
    Awaitable,
    Callable,
    ParamSpec,
    TypeVar,
    overload,
    Generator,
    cast,
)

import wrapt

from pedros.decorators._utils import callable_name, reject_generators
from pedros.logger import get_logger, normalize_log_level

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


@overload
def timed(func: Callable[P, R]) -> Callable[P, R]: ...


@overload
def timed(func: Callable[P, Awaitable[R]]) -> Callable[P, Awaitable[R]]: ...


@overload
def timed(
    *, log_level: str | None = "DEBUG"
) -> Callable[[Callable[P, R]], Callable[P, R]]: ...


@overload
def timed(
    *, log_level: str | None = "DEBUG"
) -> Callable[[Callable[P, Awaitable[R]]], Callable[P, Awaitable[R]]]: ...


def timed(
    func: Callable[P, Any] | None = None,
    *,
    log_level: str | None = "DEBUG",
) -> Any:
    """
    A decorator to measure and log the execution time of a function or method. It can
    be applied to both synchronous and asynchronous functions, and allows customization
    of the logging level.

    :param func: The function to be decorated. If not provided, the decorator can be used
        with additional configuration through keyword arguments.
    :param log_level: The logging level to use for reporting execution time. Defaults to
        "DEBUG". If set to "NONE" (case insensitive), no logging will occur.
    :return: A decorated function or an asynchronous coroutine that logs its execution
        time.
    :raises TypeError: If the function is a sync or async generator function.
    """

    def decorator(wrapped_func: Callable[P, Any]) -> Callable[P, Any]:
        reject_generators(wrapped_func)
        normalized_level = normalize_log_level(log_level)

        @wrapt.decorator
        def wrapper(
            wrapped: Callable[P, Any],
            instance: Any,
            args: tuple[Any, ...],
            kwargs: dict[str, Any],
        ) -> Any:
            @contextlib.contextmanager
            def _execute() -> Generator[None, None, None]:
                start_time = perf_counter()
                try:
                    yield
                finally:
                    elapsed = perf_counter() - start_time

                    if normalized_level is not None:
                        log_msg = f"{callable_name(wrapped)} took {_format_time(elapsed)} to execute."
                        get_logger().log(normalized_level, log_msg)

            if inspect.iscoroutinefunction(wrapped):

                async def _async_call() -> Any:
                    with _execute():
                        return await wrapped(*args, **kwargs)

                return _async_call()

            with _execute():
                return wrapped(*args, **kwargs)

        return cast(Callable[P, Any], wrapper(wrapped_func))

    return decorator(func) if func is not None else decorator
