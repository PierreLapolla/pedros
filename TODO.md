# TODO

Ideas from the 0.17.0 package review, not started.

## Improve

- [ ] Log records point to pedros files (`timed.py`), not the user's function: add its module and qualified name.
- [ ] `progbar`: define options that work on every backend (`desc`, `total`, `disable`). Today `leave=False` works with tqdm but raises `TypeError` with rich.
- [ ] Types: `@safe(re_raise=False)` can return `None` but keeps the original return type. mypy also reports 4 unreachable overloads.
- [ ] CI: run ruff and mypy.
- [ ] Tests: check which backend `progbar` uses, measure coverage with `--cov=src`, make benchmarks opt-in.
- [ ] Packaging: exclude `.idea/` from the sdist.
- [ ] Release: git tags (they stop at `v0.1.2`), changelog, Python 3.14 classifier.
- [ ] new way to write new decorators, universal_decorator only here as template and would love a better way

## Add

- [ ] `safe(default=...)`: value returned when an error is swallowed.
- [ ] `trace`: redact named arguments and limit length. Arguments are logged in full, so secrets can reach the logs.
- [ ] `timed` as a context manager: `with timed("load"):`.
- [ ] Maybe: `@retry` (check whether `tenacity` is enough first).
- [ ] Maybe: generator support in the decorators, which currently raise `TypeError`.
