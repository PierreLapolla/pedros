---
icon: lucide/loader-circle
---

# Progress bars

`progbar` wraps an iterable with a progress bar, picking a backend
automatically so your code doesn't need to know which progress bar library is
installed.

## Basic usage

```python
import time
from pedros import progbar

for _ in progbar(range(10), desc="Processing"):
    time.sleep(0.1)
```

## Backend selection

The `backend` argument controls which library renders the bar:

- `"auto"` (default): use `rich` if installed, else `tqdm`, else no bar
- `"rich"`: force the [`rich.progress`](https://rich.readthedocs.io/en/stable/progress.html) backend
- `"tqdm"`: force the [`tqdm`](https://pypi.org/project/tqdm/) backend
- `"none"`: disable the bar and return the original iterable unmodified

```python
for _ in progbar(range(10), backend="tqdm", desc="Downloading"):
    ...

for _ in progbar(range(10), backend="none"):
    ...  # plain iteration, no progress bar
```

If an explicitly requested backend isn't installed, `progbar` logs a warning
and falls back to whichever backend is available (or none).

## Options

These work the same with both backends:

- `desc`: text shown next to the bar
- `total`: number of expected items, for iterables without a length such as
  generators
- `disable`: return the original iterable, without a bar (default: `False`)
- `leave`: keep the bar on screen once finished (default: `True`)

```python
progbar(read_lines(), desc="Reading", total=1000, leave=False)
```

Any other option raises `TypeError`, so your code never depends on which
library is installed. If you need backend-specific options, use `rich` or
`tqdm` directly.

## Installing a backend

`rich` and `tqdm` are optional and auto-detected at runtime, no extras to
install: just `pip install rich` or `pip install tqdm` alongside pedros.
