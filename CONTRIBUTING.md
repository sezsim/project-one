# Contributing

Thanks for helping. Issues and pull requests are both welcome.

1. Open an issue first for anything larger than a small fix, so we can agree on the approach.
2. Fork, create a branch, and install with `pip install -e ".[dev]"`.
3. Add a test for the change. `pytest` and `ruff check .` must pass; CI runs both on Python 3.10–3.13.
4. Add a line under "Unreleased" in [CHANGELOG.md](CHANGELOG.md).

Keep the core free of runtime dependencies. Optional formats go behind an extra, like `[yaml]`.

By taking part you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).
