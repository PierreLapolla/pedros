---
icon: lucide/package-search
---

# Dependency checks

`has_dep` checks whether an optional dependency is importable. It's what
`progbar` and `setup_logging` use internally to pick a backend, and it's
available for your own code too.

```python
from pedros import has_dep

if has_dep("rich"):
    ...

if has_dep("rich.progress"):
    ...
```

Pass the import name, not the PyPI name (`yaml`, not `PyYAML`). Returns
`False` if the module can't be found.
