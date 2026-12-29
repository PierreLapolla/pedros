import functools
import pytest

from pedros.decorators.trace import trace


def test_trace_sync():
    @trace
    def func(x, y):
        return x + y

    assert func(1, 2) == 3
    assert func.__name__ == "func"


@pytest.mark.asyncio
async def test_trace_async():
    @trace
    async def func(x, y):
        return x + y

    assert await func(1, 2) == 3
    assert func.__name__ == "func"


def test_trace_logs_call_and_result(caplog):
    @trace(log_level="DEBUG")
    def func(x, y):
        return x + y

    with caplog.at_level("DEBUG", logger="pedros"):
        assert func(1, 2) == 3

    assert "calling func" in caplog.text
    assert "returned 3" in caplog.text
    assert any(record.name == "pedros" for record in caplog.records)


def test_trace_logs_error_and_reraises(caplog):
    @trace(log_level="DEBUG")
    def func():
        raise ValueError("boom")

    with caplog.at_level("DEBUG", logger="pedros"):
        with pytest.raises(ValueError, match="boom"):
            func()

    assert "func raised ValueError: boom" in caplog.text


@pytest.mark.asyncio
async def test_trace_async_error_and_reraises(caplog):
    @trace(log_level="DEBUG")
    async def func():
        raise RuntimeError("async boom")

    with caplog.at_level("DEBUG", logger="pedros"):
        with pytest.raises(RuntimeError, match="async boom"):
            await func()

    assert "func raised RuntimeError: async boom" in caplog.text


def test_trace_none_log(caplog):
    @trace(log_level="NONE")
    def func():
        return True

    with caplog.at_level("DEBUG"):
        assert func()
        assert "calling func" not in caplog.text


def test_trace_no_args():
    @trace()
    def success():
        return "ok"

    assert success() == "ok"
    assert success.__name__ == "success"


@pytest.mark.asyncio
async def test_trace_async_no_args():
    @trace()
    async def success():
        return "async ok"

    assert await success() == "async ok"


def test_trace_invalid_log_level():
    with pytest.raises(ValueError, match="Invalid log level"):

        @trace(log_level="INVALID")
        def func():
            return True

        func()


def test_trace_method():
    class MyClass:
        @trace
        def method(self, value):
            return value * 2

    obj = MyClass()
    assert obj.method(5) == 10
    assert obj.method.__name__ == "method"


@pytest.mark.asyncio
async def test_trace_async_method():
    class MyClass:
        @trace
        async def method(self, value):
            return value * 2

    obj = MyClass()
    assert await obj.method(5) == 10


def test_trace_does_not_suppress_exception():
    @trace
    def func():
        raise KeyError("not caught")

    with pytest.raises(KeyError):
        func()


def test_trace_rejects_generator_functions():
    def gen():
        yield 1

    async def async_gen():
        yield 1

    for func in (gen, async_gen, classmethod(gen)):
        with pytest.raises(TypeError, match="generator functions"):
            trace(func)


def test_trace_callable_without_name():
    assert trace(functools.partial(int, "3"))() == 3

    with pytest.raises(ValueError, match="invalid literal"):
        trace(functools.partial(int, "x"))()


def test_trace_skips_repr_when_level_disabled(caplog):
    calls = []

    class Tracked:
        def __repr__(self):
            calls.append(self)
            return "Tracked()"

    @trace(log_level="DEBUG")
    def func(x):
        return x

    with caplog.at_level("INFO", logger="pedros"):
        func(Tracked())

    assert calls == []


def test_trace_survives_failing_repr(caplog):
    class Unprintable:
        def __repr__(self):
            raise RuntimeError("repr boom")

    @trace
    def func(x):
        return x

    obj = Unprintable()
    with caplog.at_level("DEBUG", logger="pedros"):
        assert func(obj) is obj

    assert "func returned <unprintable Unprintable object>" in caplog.text


def _traced(caplog, call):
    caplog.clear()
    with caplog.at_level("DEBUG", logger="pedros"):
        call()
    assert "calling" in caplog.text
    return caplog.text


def test_trace_redacts_every_way_of_passing_an_argument(caplog):
    @trace(redact=["password"])
    def login(user, password, *rest):
        pass

    class Service:
        @trace(redact=["password"])
        def login(self, user, password):
            pass

        @trace(redact=["password"])
        @classmethod
        def class_login(cls, user, password):
            pass

    calls = [
        lambda: login("bob", "SECRET", "more"),
        lambda: login("bob", password="SECRET"),
        lambda: Service().login("bob", "SECRET"),
        lambda: Service.login(Service(), "bob", "SECRET"),
        lambda: Service.class_login("bob", "SECRET"),
    ]
    for call in calls:
        text = _traced(caplog, call)
        assert "SECRET" not in text
        assert "***" in text
        assert "bob" in text


def test_trace_redacts_variadic_arguments(caplog):
    @trace(redact=["args", "kwargs"])
    def func(x, *args, y=0, **kwargs):
        pass

    text = _traced(caplog, lambda: func("shown", "SECRET", y="visible", z="SECRET"))
    assert "SECRET" not in text
    assert "shown" in text and "visible" in text


def test_trace_redacts_key_received_by_kwargs(caplog):
    @trace(redact="token")
    def func(**kwargs):
        pass

    text = _traced(caplog, lambda: func(token="SECRET", user="bob"))
    assert "SECRET" not in text and "bob" in text


def test_trace_redact_hides_all_positional_without_signature(caplog):
    text = _traced(caplog, lambda: trace(redact=["x"])(int)("123456"))
    assert "args=(***,)" in text


def test_trace_redact_rejects_unknown_name():
    with pytest.raises(ValueError, match="pasword"):

        @trace(redact=["pasword"])
        def login(user, password):
            pass


def test_trace_max_length(caplog):
    @trace(max_length=10)
    def func(x):
        return x

    text = _traced(caplog, lambda: func("a" * 100))
    assert "returned 'aaaaaaaaa..." in text
    assert "a" * 11 not in text
