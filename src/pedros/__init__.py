"""
pedros - A collection of reusable Python utilities.

Public API:
- has_dep: Check if a dependency is available
- setup_logging: Configure logging with optional Rich support
- get_logger: Get a configured logger instance
- progbar: Progress bar for iterables with multiple backend support
- timed: Decorator or context manager to measure execution time
- safe: Decorator to encapsulate a function in a try-except block
- trace: Decorator to log a function's arguments, return value, or raised exception
- monitor: Decorator combining trace, timed, and safe with their defaults
- decorate: Build your own decorator from a function that yields once
- Call: The call of a decorated function, passed to that function
"""

from pedros.decorators.decorate import Call, decorate
from pedros.decorators.monitor import monitor
from pedros.decorators.safe import safe
from pedros.decorators.timed import timed
from pedros.decorators.trace import trace
from pedros.has_dep import has_dep
from pedros.logger import setup_logging, get_logger
from pedros.progbar import progbar

__all__ = [
    "has_dep",
    "setup_logging",
    "get_logger",
    "progbar",
    "timed",
    "safe",
    "trace",
    "monitor",
    "decorate",
    "Call",
]
