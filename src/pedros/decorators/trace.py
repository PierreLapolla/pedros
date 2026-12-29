from __future__ import annotations

import inspect
from typing import (
    Any,
    Awaitable,
    Callable,
    ParamSpec,
    TypeVar,
    overload,
    cast,
)

import wrapt

from pedros.decorators._utils import callable_name, reject_generators
from pedros.logger import get_logger, normalize_log_level

__all__ = ["trace"]

P = ParamSpec("P")
R = TypeVar("R")


def _safe_repr(obj: Any) -> str:
    try:
        return repr(obj)
    except Exception:
        return f"<unprintable {type(obj).__name__} object>"


@overload
def trace(func: Callable[P, R]) -> Callable[P, R]: ...


@overload
def trace(func: Callable[P, Awaitable[R]]) -> Callable[P, Awaitable[R]]: ...


@overload
def trace(
    *, log_level: str | None = "DEBUG"
) -> Callable[[Callable[P, R]], Callable[P, R]]: ...


@overload
def trace(
    *, log_level: str | None = "DEBUG"
) -> Callable[[Callable[P, Awaitable[R]]], Callable[P, Awaitable[R]]]: ...


def trace(
    func: Callable[P, Any] | None = None,
    *,
    log_level: str | None = "DEBUG",
) -> Any:
    """
    A decorator to log a function's arguments and return value, or the exception it
    raised. It never catches or suppresses exceptions, purely observational, and can
    be applied to both synchronous and asynchronous functions.

    :param func: The function to be decorated. If not provided, the decorator can be
        used with additional configuration through keyword arguments.
    :param log_level: The logging level to use for call/return/error traces. Defaults
        to "DEBUG". If set to "NONE" (case insensitive), no logging will occur.
    :return: A decorated function or an asynchronous coroutine that logs its calls.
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
            def _log(message: Callable[[], str]) -> None:
                # Lazy message: repr() of arguments is wasted work when disabled.
                if normalized_level is not None:
                    logger = get_logger()
                    if logger.isEnabledFor(normalized_level):
                        logger.log(normalized_level, message())

            def _log_entry() -> None:
                _log(
                    lambda: (
                        f"calling {callable_name(wrapped)}"
                        f"(args={_safe_repr(args)}, kwargs={_safe_repr(kwargs)})"
                    )
                )

            def _log_result(result: Any) -> None:
                _log(lambda: f"{callable_name(wrapped)} returned {_safe_repr(result)}")

            def _log_error(exc: Exception) -> None:
                _log(
                    lambda: (
                        f"{callable_name(wrapped)} raised {type(exc).__name__}: {exc}"
                    )
                )

            if inspect.iscoroutinefunction(wrapped):

                async def _async_call() -> Any:
                    _log_entry()
                    try:
                        result = await wrapped(*args, **kwargs)
                    except Exception as e:
                        _log_error(e)
                        raise
                    _log_result(result)
                    return result

                return _async_call()

            _log_entry()
            try:
                result = wrapped(*args, **kwargs)
            except Exception as e:
                _log_error(e)
                raise
            _log_result(result)
            return result

        return cast(Callable[P, Any], wrapper(wrapped_func))

    return decorator(func) if func is not None else decorator
