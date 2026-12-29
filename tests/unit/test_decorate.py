import functools
import inspect
from pathlib import Path

import pytest

from pedros import decorate, monitor, safe, timed, trace


def record(events):
    """Build a decorator that records what happens around the call."""

    def decorator(func=None, *, tag="call"):
        def around(call):
            events.append((tag, call.name, call.args, call.kwargs))
            try:
                yield
                events.append(("result", call.result))
            except ValueError as e:
                events.append(("error", str(e)))
                raise
            finally:
                events.append("end")

        return decorate(func, around)

    return decorator


def test_decorate_bare_and_configured():
    events = []
    decorator = record(events)

    @decorator
    def add(x, y):
        return x + y

    @decorator(tag="configured")
    def double(x):
        return x * 2

    assert add(1, y=2) == 3
    assert double(4) == 8
    assert events == [
        ("call", "add", (1,), {"y": 2}),
        ("result", 3),
        "end",
        ("configured", "double", (4,), {}),
        ("result", 8),
        "end",
    ]


def test_decorate_preserves_metadata():
    @record([])
    def add(x: int, y: int) -> int:
        """Add."""
        return x + y

    assert add.__name__ == "add"
    assert add.__doc__ == "Add."
    assert list(inspect.signature(add).parameters) == ["x", "y"]


@pytest.mark.asyncio
async def test_decorate_async():
    events = []

    @record(events)
    async def add(x, y):
        return x + y

    coroutine = add(1, 2)
    assert events == []  # nothing runs before the await
    assert await coroutine == 3
    assert events == [("call", "add", (1, 2), {}), ("result", 3), "end"]


def test_decorate_error_reaches_around_and_caller():
    events = []

    @record(events)
    def fail():
        raise ValueError("boom")

    with pytest.raises(ValueError, match="boom"):
        fail()
    assert events[1:] == [("error", "boom"), "end"]


@pytest.mark.asyncio
async def test_decorate_can_replace_result_and_suppress():
    def around(call):
        call.result = "fallback"
        try:
            yield
            call.result += "!"
        except ValueError:
            pass

    @functools.partial(decorate, around=around)
    def run(fail):
        if fail:
            raise ValueError
        return "ok"

    @functools.partial(decorate, around=around)
    async def run_async(fail):
        return run.__wrapped__(fail)

    assert run(False) == "ok!"
    assert run(True) == "fallback"
    assert await run_async(False) == "ok!"
    assert await run_async(True) == "fallback"


@pytest.mark.asyncio
async def test_decorate_methods():
    events = []
    decorator = record(events)

    class Service:
        @decorator
        def method(self, x):
            return x

        @decorator
        async def async_method(self, x):
            return x

        @decorator
        @classmethod
        def class_method(cls, x):
            return cls, x

        @decorator
        @staticmethod
        def static_method(x):
            return x

    service = Service()
    assert service.method(1) == 1
    assert Service.method(service, 1) == 1
    assert await service.async_method(1) == 1
    assert await Service.async_method(service, 1) == 1
    assert Service.class_method(1) == (Service, 1)
    assert Service.static_method(1) == 1
    # self and cls are never part of the arguments
    assert all(e[2] == (1,) for e in events if e[0] == "call")


def test_decorate_rejects_generator_functions():
    def gen():
        yield 1

    with pytest.raises(TypeError, match="generator functions"):
        record([])(gen)


@pytest.mark.parametrize("decorator", [timed, safe, trace, monitor])
def test_logs_point_to_the_decorated_function(decorator, caplog):
    @decorator
    def func(fail):
        if fail:
            raise ValueError("boom")

    with caplog.at_level("DEBUG", logger="pedros"):
        func(False)
        with pytest.raises(ValueError):
            func(True)

    assert caplog.records
    expected = inspect.unwrap(func).__code__.co_firstlineno
    for log in caplog.records:
        assert (Path(log.pathname), log.lineno) == (Path(__file__), expected)
        assert log.funcName == "func"
