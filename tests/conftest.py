import pytest

from pedros import setup_logging


@pytest.fixture(autouse=True)
def pedros_logs_reach_caplog():
    """caplog listens on root, so the pedros logger must propagate in every test."""
    setup_logging(add_handler=False, propagate=True)
