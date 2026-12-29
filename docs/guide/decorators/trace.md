---
icon: lucide/scan-search
---

# `@trace`

Logs a function's arguments and return value, or the exception it raised.
Purely observational: it never catches or suppresses exceptions, they
always propagate exactly as they would without the decorator.

```python
from pedros import trace


@trace
def add(x, y):
    return x + y


add(1, 2)
# Logs (DEBUG): "calling add(args=(1, 2), kwargs={})"
# Logs (DEBUG): "add returned 3"
```

`@trace` logs at `DEBUG` by default, which stays silent unless you've
raised `pedros`'s verbosity, see the
[logging guide](../logging.md#pedross-own-logging).

On an exception, it logs the exception instead of the return value, then
re-raises:

```python
@trace
def risky():
    raise ValueError("boom")


risky()
# Logs (DEBUG): "calling risky(args=(), kwargs={})"
# Logs (DEBUG): "risky raised ValueError: boom"
# ... then ValueError propagates normally
```

## Options

- `log_level`: level used for the call/return/error trace, or `"NONE"` to
  disable tracing entirely (default: `"DEBUG"`)
- `redact`: names of parameters to log as `***` (default: none)
- `max_length`: maximum number of characters logged for the positional
  arguments, the keyword arguments, and the return value, each (default: no
  limit)

```python
@trace(log_level="INFO")
def process_data():
    return "result"
```

## Hiding secrets

`@trace` logs every argument in full. Use `redact` for anything that must
not reach your logs:

```python
@trace(redact=["password"])
def login(user, password): ...


login("bob", "hunter2")
# Logs (DEBUG): "calling login(args=('bob', ***), kwargs={})"
```

A name that isn't a parameter raises `ValueError`, so a typo can't leak a
secret. That check is skipped for functions taking `**kwargs`.

!!! warning
    Only arguments are redacted. Return values and exception messages are
    logged as they are.

## Combining with `@safe`

`@trace` never suppresses exceptions, so it composes cleanly with `@safe`
when you want both a full call/return/error trace and error handling:

```python
from pedros import trace, safe


@trace
@safe(re_raise=False)
def risky_operation():
    raise ValueError("Something went wrong")
```
