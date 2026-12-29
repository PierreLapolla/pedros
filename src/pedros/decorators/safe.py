from __future__ import annotations

from functools import partial
from typing import (
    Any,
    Callable,
    Coroutine,
    Generator,
    Literal,
    ParamSpec,
    Protocol,
    TypeVar,
    overload,
)

from pedros.decorators._utils import log_from
from pedros.decorators.decorate import Call, decorate
from pedros.logger import normalize_log_level

__all__ = ["safe"]

P = ParamSpec("P")
R = TypeVar("R")
D = TypeVar("D")
D_co = TypeVar("D_co", covariant=True)


class _SuppressingDecorator(Protocol[D_co]):
    """Adds the default's type to the return type of the decorated function."""

    @overload
    def __call__(
        self, func: Callable[P, Coroutine[Any, Any, R]], /
    ) -> Callable[P, Coroutine[Any, Any, R | D_co]]: ...

    @overload
    def __call__(self, func: Callable[P, R], /) -> Callable[P, R | D_co]: ...


@overload
def safe(func: Callable[P, R]) -> Callable[P, R]: ...


@overload
def safe(
    *,
    catch: type[Exception] | tuple[type[Exception], ...] = Exception,
    log_level: str | None = "ERROR",
    re_raise: Literal[True] = True,
    on_error: Callable[[Exception], Any] | None = None,
    on_finally: Callable[[], Any] | None = None,
) -> Callable[[Callable[P, R]], Callable[P, R]]: ...


@overload
def safe(
    *,
    catch: type[Exception] | tuple[type[Exception], ...] = Exception,
    log_level: str | None = "ERROR",
    re_raise: bool,
    on_error: Callable[[Exception], Any] | None = None,
    on_finally: Callable[[], Any] | None = None,
    default: None = None,
) -> _SuppressingDecorator[None]: ...


@overload
def safe(
    *,
    catch: type[Exception] | tuple[type[Exception], ...] = Exception,
    log_level: str | None = "ERROR",
    re_raise: bool,
    on_error: Callable[[Exception], Any] | None = None,
    on_finally: Callable[[], Any] | None = None,
    default: D,
) -> _SuppressingDecorator[D]: ...


def safe(
    func: Callable[P, Any] | None = None,
    *,
    catch: type[Exception] | tuple[type[Exception], ...] = Exception,
    log_level: str | None = "ERROR",
    re_raise: bool = True,
    on_error: Callable[[Exception], Any] | None = None,
    on_finally: Callable[[], Any] | None = None,
    default: Any = None,
) -> Any:
    """
    A decorator function for safely executing another function within a context
    where exceptions can be logged, handled, and optionally propagated or suppressed.
    This utility can also execute additional actions when an error occurs or after the
    final execution, whether an exception was raised or not.

    :param func: The target function to be decorated. If not provided, the decorator
        is returned to be used with a target function. Defaults to None.
    :param catch: The type of exception or a tuple of exception types to catch.
        Defaults to Exception.
    :param log_level: The logging level to use when an exception is caught. If set to
        "NONE", no logging is performed. Defaults to "ERROR".
    :param re_raise: Determines whether the caught exceptions should be re-raised
        after handling. If True, the exception is re-raised. If False, the exception
        is suppressed. Defaults to True.
    :param on_error: An optional callable to be executed when an exception is caught.
        The callable should accept the exception instance as its parameter. Defaults
        to None.
    :param on_finally: An optional callable to be executed in a `finally` block after
        the function execution, regardless of whether an exception was raised or not.
        It does not accept any parameters. Defaults to None.
    :param default: The value returned when an exception is suppressed. The same object
        is returned every time, so avoid mutable values. Requires `re_raise=False`.
        Defaults to None.
    :return: If `func` is provided, it returns the decorated version of `func`. If
        `func` is None, it returns the decorator to be used with a target function.
    :raises TypeError: If the function is a sync or async generator function.
    :raises ValueError: If `default` is given while `re_raise` is True.
    """

    if default is not None and re_raise:
        raise ValueError("'default' requires re_raise=False")
    level = normalize_log_level(log_level)

    def around(call: Call) -> Generator[None, None, None]:
        try:
            yield
        except catch as e:
            log_from(
                call.func,
                level,
                partial("Error in {}: {}".format, call.name, e),
                exc_info=(type(e), e, e.__traceback__),
            )

            if on_error:
                on_error(e)

            if re_raise:
                raise
            call.result = default
        finally:
            if on_finally:
                on_finally()

    return decorate(func, around)
