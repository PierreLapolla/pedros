import functools
import logging
from unittest.mock import MagicMock

import pytest

from pedros.decorators.safe import safe


def test_safe_sync_success():
    @safe
    def success():
        return "ok"

    assert success() == "ok"
    assert success.__name__ == "success"


def test_safe_sync_error_re_raise(caplog):
    @safe(re_raise=True)
    def fail():
        raise ValueError("test error")

    with caplog.at_level(logging.ERROR):
        with pytest.raises(ValueError, match="test error"):
            fail()
        assert "Error in fail: test error" in caplog.text


def test_safe_sync_error_no_re_raise(caplog):
    @safe(re_raise=False)
    def fail():
        raise ValueError("test error")

    with caplog.at_level(logging.ERROR):
        result = fail()
        assert result is None
        assert "Error in fail: test error" in caplog.text


def test_safe_logs_through_pedros_logger(caplog):
    @safe(re_raise=False)
    def fail():
        raise ValueError("module logger")

    with caplog.at_level(logging.ERROR, logger="pedros"):
        fail()

    assert "Error in fail: module logger" in caplog.text
    assert any(record.name == "pedros" for record in caplog.records)


def test_safe_callbacks():
    on_error = MagicMock()
    on_finally = MagicMock()

    @safe(on_error=on_error, on_finally=on_finally, re_raise=False)
    def fail():
        raise ValueError("boom")

    fail()
    on_error.assert_called_once()
    assert isinstance(on_error.call_args[0][0], ValueError)
    on_finally.assert_called_once()


def test_safe_finally_only():
    on_finally = MagicMock()

    @safe(on_finally=on_finally)
    def success():
        return 1

    assert success() == 1
    on_finally.assert_called_once()


@pytest.mark.asyncio
async def test_safe_async_success():
    @safe
    async def success():
        return "async ok"

    assert await success() == "async ok"
    assert success.__name__ == "success"


@pytest.mark.asyncio
async def test_safe_async_error(caplog):
    @safe(re_raise=False)
    async def fail():
        raise RuntimeError("async fail")

    with caplog.at_level(logging.ERROR):
        result = await fail()
        assert result is None
        assert "Error in fail: async fail" in caplog.text


def test_safe_method():
    class Test:
        @safe(re_raise=False)
        def method(self):
            raise ValueError("method fail")

    t = Test()
    assert t.method() is None


@pytest.mark.asyncio
async def test_safe_async_method():
    class Test:
        @safe(re_raise=False)
        async def method(self):
            raise ValueError("async method fail")

    t = Test()
    assert await t.method() is None


def test_safe_different_log_level(caplog):
    @safe(log_level="WARNING", re_raise=False)
    def fail():
        raise ValueError("warn me")

    with caplog.at_level(logging.WARNING):
        fail()
        assert "Error in fail: warn me" in caplog.text
        # Check it's not ERROR level but WARNING
        for record in caplog.records:
            if "warn me" in record.message:
                assert record.levelno == logging.WARNING


def test_safe_no_log(caplog):
    @safe(log_level=None, re_raise=False)
    def fail():
        raise ValueError("silent fail")

    with caplog.at_level(logging.DEBUG):
        fail()
        assert "silent fail" not in caplog.text


def test_safe_catch_specific():
    @safe(catch=ValueError, re_raise=False)
    def fail():
        raise ValueError("catch me")

    assert fail() is None


def test_safe_catch_specific_re_raise_others():
    @safe(catch=ValueError, re_raise=False)
    def fail():
        raise TypeError("don't catch me")

    with pytest.raises(TypeError):
        fail()


def test_safe_catch_tuple():
    @safe(catch=(ValueError, TypeError), re_raise=False)
    def fail_val():
        raise ValueError("val")

    @safe(catch=(ValueError, TypeError), re_raise=False)
    def fail_type():
        raise TypeError("type")

    assert fail_val() is None
    assert fail_type() is None


def test_safe_none_log_string(caplog):
    @safe(log_level="NONE", re_raise=False)
    def fail():
        raise ValueError("silent fail")

    with caplog.at_level(logging.DEBUG):
        fail()
        assert "silent fail" not in caplog.text


def test_safe_no_args():
    @safe()
    def success():
        return "ok"

    assert success() == "ok"
    assert success.__name__ == "success"


@pytest.mark.asyncio
async def test_safe_async_no_args():
    @safe()
    async def success():
        return "async ok"

    assert await success() == "async ok"
    assert success.__name__ == "success"


def test_safe_invalid_log_level():
    with pytest.raises(ValueError, match="Invalid log level"):

        @safe(log_level="INVALID", re_raise=False)
        def fail():
            raise ValueError("boom")

        fail()


def test_safe_rejects_generator_functions():
    def gen():
        yield 1

    async def async_gen():
        yield 1

    for func in (gen, async_gen, classmethod(gen)):
        with pytest.raises(TypeError, match="generator functions"):
            safe(func)


def test_safe_callable_without_name():
    assert safe(functools.partial(int, "3"))() == 3

    with pytest.raises(ValueError, match="invalid literal"):
        safe(functools.partial(int, "x"))()


@pytest.mark.asyncio
async def test_safe_default():
    @safe(re_raise=False, default=0)
    def parse(text):
        return int(text)

    @safe(re_raise=False, default=0)
    async def parse_async(text):
        return int(text)

    assert (parse("3"), parse("x")) == (3, 0)
    assert (await parse_async("3"), await parse_async("x")) == (3, 0)


def test_safe_default_requires_suppressing():
    with pytest.raises(ValueError, match="re_raise=False"):
        safe(default=0)


def test_safe_log_includes_traceback(caplog):
    @safe(re_raise=False)
    def fail():
        raise ValueError("boom")

    with caplog.at_level("ERROR", logger="pedros"):
        fail()

    assert "Traceback" in caplog.text
