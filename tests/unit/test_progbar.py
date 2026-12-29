import importlib
from unittest.mock import patch

import pytest

from pedros.progbar import progbar

progbar_module = importlib.import_module("pedros.progbar")


@pytest.fixture
def backends():
    """Replace both libraries with mocks, to see which one is called and how."""
    with patch("rich.progress.track") as rich, patch("tqdm.tqdm") as tqdm:
        yield {"rich": rich, "tqdm": tqdm}


def install(monkeypatch, *names):
    monkeypatch.setattr(progbar_module, "has_dep", lambda name: name in names)


@pytest.mark.parametrize(
    ("requested", "installed", "expected", "warning"),
    [
        ("auto", ("rich", "tqdm"), "rich", None),
        ("auto", ("tqdm",), "tqdm", None),
        ("auto", (), None, "No progress bar library found"),
        ("rich", ("rich", "tqdm"), "rich", None),
        ("rich", ("tqdm",), "tqdm", "'rich' is not installed"),
        ("rich", (), None, "'rich' is not installed"),
        ("tqdm", ("rich", "tqdm"), "tqdm", None),
        (" TQDM ", ("rich", "tqdm"), "tqdm", None),
        ("tqdm", ("rich",), "rich", "'tqdm' is not installed"),
        ("none", ("rich", "tqdm"), None, None),
        ("invalid", ("rich", "tqdm"), "rich", "Invalid backend"),
    ],
)
def test_progbar_backend_selection(
    monkeypatch, caplog, backends, requested, installed, expected, warning
):
    install(monkeypatch, *installed)
    items = [1, 2]

    result = progbar(items, backend=requested)

    if expected is None:
        assert result is items
    else:
        assert result is backends[expected].return_value
    assert [n for n, mock in backends.items() if mock.called] == (
        [expected] if expected else []
    )
    if warning:
        assert warning in caplog.text
    else:
        assert not caplog.records


def test_progbar_translates_options(backends):
    items = [1, 2]
    for backend in backends:
        progbar(items, "Load", total=5, leave=False, backend=backend)

    backends["rich"].assert_called_once_with(
        items, description="Load", total=5, transient=True
    )
    backends["tqdm"].assert_called_once_with(items, desc="Load", total=5, leave=False)


def test_progbar_disable(backends):
    items = [1, 2]
    assert progbar(items, disable=True) is items
    assert not any(mock.called for mock in backends.values())


@pytest.mark.parametrize("backend", ["rich", "tqdm"])
def test_progbar_options_with_real_backends(backend):
    items = (i for i in range(3))
    bar = progbar(items, desc="Load", total=3, leave=False, backend=backend)
    assert list(bar) == [0, 1, 2]


@pytest.mark.parametrize("backend", ["rich", "tqdm", "none"])
def test_progbar_rejects_backend_specific_options(backend):
    with pytest.raises(TypeError, match="colour"):
        progbar([1], backend=backend, colour="red")


def test_progbar_no_backend():
    """Test progbar with no backend (returns original iterable)."""
    test_data = [1, 2, 3]

    # Test with backend="none" - should return original iterable
    result = progbar(test_data, backend="none")
    assert list(result) == test_data


def test_progbar_invalid_backend():
    """Test progbar with invalid backend (falls back to auto)."""
    test_data = [1, 2, 3]

    # Invalid backend should fall back to auto
    result = progbar(test_data, backend="invalid_backend")
    # Should still work, either with a backend or return original
    assert list(result) == test_data


def test_progbar_empty_iterable():
    """Test progbar with empty iterable."""
    empty_data = []

    result = progbar(empty_data)
    assert list(result) == []


def test_progbar_generator():
    """Test progbar with generator."""

    def test_generator():
        yield 1
        yield 2
        yield 3

    result = progbar(test_generator())
    assert list(result) == [1, 2, 3]


def test_progbar_list():
    """Test progbar with regular list."""
    test_data = [1, 2, 3, 4, 5]

    result = progbar(test_data)
    assert list(result) == test_data


def test_progbar_tuple():
    """Test progbar with tuple."""
    test_data = (1, 2, 3)

    result = progbar(test_data)
    assert list(result) == list(test_data)


def test_progbar_range():
    """Test progbar with range."""
    test_data = range(5)

    result = progbar(test_data)
    assert list(result) == [0, 1, 2, 3, 4]
