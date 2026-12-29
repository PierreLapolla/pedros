---
icon: lucide/at-sign
---

# Decorators

pedros ships four ready-to-use decorators, all built on
[`wrapt`](https://pypi.org/project/wrapt/) so they preserve signatures and
work transparently on sync and async functions, used bare (`@timed`) or
configured (`@timed(...)`):

- [`@timed`](timed.md): logs how long a function took to run
- [`@safe`](safe.md): wraps a function in a try/except, with logging,
  callbacks, and optional re-raising
- [`@trace`](trace.md): logs a function's arguments, return value, or raised
  exception, without ever suppressing the exception
- [`@monitor`](monitor.md): combines all three above with their defaults,
  no configuration of its own

Generator functions (sync or async, using `yield`) are not supported:
decorating one raises `TypeError`.

Logs show the file and line of the decorated function, not of pedros.

To write your own decorator with the same behavior, see
[Write your own decorator](custom.md).
