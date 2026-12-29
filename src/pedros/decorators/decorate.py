from __future__ import annotations

import contextlib
import inspect
from dataclasses import dataclass
from typing import Any, Callable, Generator

import wrapt

from pedros.decorators._utils import callable_name, reject_generators

__all__ = ["Call", "decorate"]


@dataclass
class Call:
    """
    One call of a decorated function, as seen by the ``around`` function.

    :ivar func: The function being called, already bound for methods.
    :ivar args: Positional arguments, without ``self`` or ``cls`` for methods.
    :ivar kwargs: Keyword arguments.
    :ivar result: The return value, set once the function succeeds. This is what the
        caller receives, so ``around`` can replace it.
    """

    func: Callable[..., Any]
    args: tuple[Any, ...]
    kwargs: dict[str, Any]
    result: Any = None

    @property
    def name(self) -> str:
        """The function's name, or its type's name if it has none."""
        return callable_name(self.func)


def decorate(
    func: Callable[..., Any] | None,
    around: Callable[[Call], Generator[None, None, None]],
) -> Any:
    """
    Build a decorator from a function that yields once, where the call happens.

    The result works bare (``@my_decorator``) or configured (``@my_decorator(...)``),
    on sync and async functions and on methods.

    ```python
    def announce(func=None, *, prefix=">"):
        def around(call):
            print(prefix, "calling", call.name)
            yield
            print(prefix, "returned", call.result)

        return decorate(func, around)
    ```

    An exception raised by the function is raised at the ``yield``. If ``around``
    catches it without raising again, the caller receives ``call.result``.

    :param func: The function to decorate, or None when the decorator is being
        configured.
    :param around: Generator function receiving the :class:`Call`. It must yield
        exactly once.
    :return: The decorated function, or a decorator if ``func`` is None.
    :raises TypeError: If the function is a sync or async generator function.
    """
    managed = contextlib.contextmanager(around)

    @wrapt.decorator
    def wrapper(
        wrapped: Callable[..., Any],
        instance: Any,
        args: tuple[Any, ...],
        kwargs: dict[str, Any],
    ) -> Any:
        call = Call(wrapped, args, kwargs)

        if inspect.iscoroutinefunction(wrapped):

            async def _async_call() -> Any:
                with managed(call):
                    call.result = await wrapped(*args, **kwargs)
                return call.result

            return _async_call()

        with managed(call):
            call.result = wrapped(*args, **kwargs)
        return call.result

    def decorator(wrapped_func: Callable[..., Any]) -> Any:
        reject_generators(wrapped_func)
        return wrapper(wrapped_func)

    return decorator(func) if func is not None else decorator
