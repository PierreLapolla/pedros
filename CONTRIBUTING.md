# Contributing

Contributions are welcome! To set up a dev environment:

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Clone the repo and install dependencies:
   ```bash
   git clone https://github.com/pierrelapolla/pedros.git
   cd pedros
   uv sync --group dev --group docs
   ```
3. Install the pre-commit hooks:
   ```bash
   uv run pre-commit install
   ```
4. Run the test suite:
   ```bash
   uv run pytest
   ```
   Benchmarks are opt-in:
   ```bash
   uv run pytest tests/performance
   ```
5. Preview the docs locally:
   ```bash
   uv run --group docs zensical serve
   ```

Before opening a pull request, run the hooks and the type checker, as CI does:
```bash
uv run pre-commit run --all-files
uv run --group lint mypy src
```

## Docs structure

"Edit this page" on the docs site opens the page on the `docs-edits` branch.
Open a pull request from it to `master` to publish the changes, and don't
delete the branch afterwards: every edit link points to it.

The site follows [Diátaxis](https://diataxis.fr/): **Get Started**
(`docs/index.md`) is the only tutorial page, **Guide** (`docs/guide/`) is
how-to content — one page per feature, real code first, options as a bullet
list, no filler sections — and **API Reference** (`docs/reference.md`) is a
flat, hand-maintained list of every public signature. Keep new pages in
whichever bucket matches; don't blend tutorial prose into a guide page or
vice versa.

Writing a new decorator? Build it on `decorate`, like `@timed`, `@safe`, and
`@trace`: see `docs/guide/decorators/custom.md`.
