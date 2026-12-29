---
icon: lucide/blocks
---

# Write your own decorator

`decorate` turns one function into a decorator. That function receives the
call and yields once, where the decorated function runs.

```python
from pedros import decorate


def announce(func=None, *, prefix=">"):
    def around(call):
        print(prefix, "calling", call.name)  # before
        try:
            yield  # the function runs here
            print(prefix, "returned", call.result)  # success
        except Exception as e:
            print(prefix, "raised", e)  # error
            raise
        finally:
            print(prefix, "done")  # always

    return decorate(func, around)
```

Keep only the parts you need: a bare `yield` between two lines is enough.
The decorator then works bare or configured, on sync and async functions
and on methods:

```python
@announce
def add(x, y):
    return x + y


@announce(prefix="!")
async def fetch(url): ...
```

This is what `@timed`, `@safe`, and `@trace` are built on.

## The call

- `call.name`: the function's name
- `call.args`, `call.kwargs`: the arguments, without `self` or `cls`
- `call.func`: the function itself
- `call.result`: the return value, available after the `yield`

The caller receives `call.result`, so you can replace it:

```python
def rounded(func=None, *, digits=2):
    def around(call):
        yield
        call.result = round(call.result, digits)

    return decorate(func, around)
```

## Errors

An exception from the function is raised at the `yield`. If you catch it
without raising it again, the caller receives `call.result`, which is `None`
unless you set it.

## Limits

- `around` must yield exactly once, so it can't skip or repeat the call.
- `around` is a normal function, even for async functions: it can't `await`.
- Generator functions can't be decorated and raise `TypeError`.
