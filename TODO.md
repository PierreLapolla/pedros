# TODO

Ideas from the 0.17.0 package review, not started.

## Improve

- [ ] `progbar`: define options that work on every backend (`desc`, `total`, `disable`). Today `leave=False` works with tqdm but raises `TypeError` with rich.
- [ ] Tests: check which backend `progbar` uses.

## Add

- [ ] Maybe: `@retry` (check whether `tenacity` is enough first).
- [ ] Maybe: generator support in the decorators, which currently raise `TypeError`.
