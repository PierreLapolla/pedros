---
name: pedros
description: Use when adding logging, progress bars, timing, error handling, or call tracing to Python code in a project that depends on pedros.
---

This project uses `pedros` for logging, progress bars, and
timing/error/trace decorators. Prefer it over hand-rolled equivalents.
Full docs: https://pierrelapolla.github.io/pedros/llms-full.txt

- Logging: `setup_logging(level=..., logger_name="my_package")` once at
  startup, then `get_logger("my_package")`. It never touches root logging.
- Progress bars: wrap iterables in `progbar(iterable, desc="...")`. Do not
  import `tqdm` or `rich.progress` directly: `progbar` picks whichever is
  installed, or none. Its only options are `desc`, `total`, `disable`,
  `leave`, and `backend`.
- Decorators work bare or configured, on sync and async functions
  (not generators, which raise `TypeError`):
  - `@timed`: logs execution time at DEBUG; `with timed("name"):` times a
    block
  - `@safe`: catches, logs at ERROR, and re-raises by default; pass
    `re_raise=False` only to swallow errors on purpose, with
    `default=...` to choose the returned value
  - `@trace`: logs args, return value, or exception at DEBUG; never
    suppresses. Pass `redact=["password"]` for any secret parameter
  - `@monitor`: all three with defaults, no options; stack them individually
    to configure
- Custom decorators: build them with `decorate(func, around)`, where `around(call)`
  is a generator that yields once. It handles sync, async and methods.
- The decorators and `progbar` log through the `pedros` logger, INFO by
  default, so DEBUG output from `@timed`/`@trace` is silent until
  `setup_logging(level=logging.DEBUG)` is called.
- Optional dependency checks: `has_dep("rich")` instead of try/except imports.
