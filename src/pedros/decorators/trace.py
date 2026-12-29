from __future__ import annotations

import inspect
from functools import partial
from typing import Any, Callable, Iterable, Generator, ParamSpec, TypeVar, overload

import wrapt

from pedros.decorators._utils import callable_name, log_from
from pedros.decorators.decorate import Call, decorate
from pedros.logger import normalize_log_level

__all__ = ["trace"]

P = ParamSpec("P")
R = TypeVar("R")


class _Redacted:
    def __repr__(self) -> str:
        return "***"


_REDACTED = _Redacted()


def _safe_repr(obj: Any, max_length: int | None) -> str:
    try:
        text = repr(obj)
    except Exception:
        text = f"<unprintable {type(obj).__name__} object>"
    if max_length is not None and len(text) > max_length:
        return f"{text[:max_length]}..."
    return text


def _parameters(func: Callable[..., Any]) -> list[inspect.Parameter] | None:
    """Return the parameters that positional arguments map to, None if unknown."""
    try:
        params = list(inspect.signature(func).parameters.values())
    except (TypeError, ValueError):
        return None
    # `Class.method(obj, ...)`: wrapt binds obj, but the signature still shows self.
    if isinstance(func, wrapt.PartialCallableObjectProxy):
        return params[1:]
    return params


def _check_redact(func: Callable[..., Any], redact: frozenset[str]) -> None:
    """Reject unknown names: a typo would silently log the secret."""
    params = _parameters(getattr(func, "__func__", func))
    if params is None or any(p.kind is p.VAR_KEYWORD for p in params):
        return
    unknown = redact - {p.name for p in params}
    if unknown:
        raise ValueError(
            f"'redact' names not found in the parameters of '{callable_name(func)}': "
            f"{', '.join(sorted(unknown))}"
        )


def _redact_arguments(
    call: Call, redact: frozenset[str]
) -> tuple[tuple[Any, ...], dict[str, Any]]:
    """Replace redacted arguments, hiding any that cannot be matched to a name."""
    params = _parameters(call.func) or []
    named = {p.name for p in params if p.kind is not p.VAR_KEYWORD}
    hide_extra = any(p.kind is p.VAR_KEYWORD and p.name in redact for p in params)

    shown: list[str] = []  # name of the parameter receiving each positional argument
    for param in params:
        if param.kind is param.VAR_POSITIONAL:
            shown += [param.name] * (len(call.args) - len(shown))
        elif param.kind is not param.KEYWORD_ONLY:
            shown.append(param.name)

    args = tuple(
        arg if i < len(shown) and shown[i] not in redact else _REDACTED
        for i, arg in enumerate(call.args)
    )
    kwargs = {
        key: _REDACTED if key in redact or (hide_extra and key not in named) else value
        for key, value in call.kwargs.items()
    }
    return args, kwargs


@overload
def trace(func: Callable[P, R]) -> Callable[P, R]: ...


@overload
def trace(
    *,
    log_level: str | None = "DEBUG",
    redact: Iterable[str] = (),
    max_length: int | None = None,
) -> Callable[[Callable[P, R]], Callable[P, R]]: ...


def trace(
    func: Callable[P, Any] | None = None,
    *,
    log_level: str | None = "DEBUG",
    redact: Iterable[str] = (),
    max_length: int | None = None,
) -> Any:
    """
    A decorator to log a function's arguments and return value, or the exception it
    raised. It never catches or suppresses exceptions, purely observational, and can
    be applied to both synchronous and asynchronous functions.

    :param func: The function to be decorated. If not provided, the decorator can be
        used with additional configuration through keyword arguments.
    :param log_level: The logging level to use for call/return/error traces. Defaults
        to "DEBUG". If set to "NONE" (case insensitive), no logging will occur.
    :param redact: Names of parameters to log as `***`. Only arguments are redacted:
        return values and exception messages are logged as they are.
    :param max_length: Maximum number of characters logged for the positional
        arguments, the keyword arguments, and the return value, each. Defaults to
        None, no limit.
    :return: A decorated function or an asynchronous coroutine that logs its calls.
    :raises TypeError: If the function is a sync or async generator function.
    :raises ValueError: If a `redact` name is not a parameter of a function that takes
        no `**kwargs`.
    """
    level = normalize_log_level(log_level)
    redacted = frozenset([redact] if isinstance(redact, str) else redact)

    def around(call: Call) -> Generator[None, None, None]:
        def entry() -> str:
            args, kwargs = call.args, call.kwargs
            if redacted:
                args, kwargs = _redact_arguments(call, redacted)
            return (
                f"calling {call.name}(args={_safe_repr(args, max_length)}, "
                f"kwargs={_safe_repr(kwargs, max_length)})"
            )

        log_from(call.func, level, entry)
        try:
            yield
        except Exception as e:
            log_from(
                call.func,
                level,
                partial("{} raised {}: {}".format, call.name, type(e).__name__, e),
            )
            raise
        log_from(
            call.func,
            level,
            lambda: f"{call.name} returned {_safe_repr(call.result, max_length)}",
        )

    def decorator(wrapped_func: Callable[P, Any]) -> Any:
        _check_redact(wrapped_func, redacted)
        return decorate(wrapped_func, around)

    return decorator(func) if func is not None else decorator
