# auditkit

[![CI](https://github.com/sezsim/project-one/actions/workflows/ci.yml/badge.svg)](https://github.com/sezsim/project-one/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Turn UX audit findings into consistent reports, and see what changed between two audit rounds.

Most heuristic evaluations and accessibility reviews end up as a spreadsheet. Every team formats
the summary differently, severities drift, and when the next round comes nobody can say for sure
what was fixed. `auditkit` reads findings from CSV, JSON or YAML, checks them, and produces the
same report every time.

- **Validate**: every problem in the file is listed at once, with the row it is on.
- **Report**: Markdown, HTML or JSON, with a summary per scope, a table by area and a priority list.
- **Diff**: compare two rounds and see what is new, resolved, reopened, worse or better.
  `--fail-on-regression` makes it usable as a CI gate.

Scopes (for example `product` and `website`) are always reported side by side and never added up
into one score, because two different surfaces aren't one number.

## Install

```bash
pip install "git+https://github.com/sezsim/project-one.git"
```

Add `[yaml]` for YAML input. Python 3.10+, no other dependencies.

## Usage

```bash
auditkit validate examples/round-1.csv
```

```bash
auditkit report examples/round-1.csv -f html -o report.html
```

```bash
auditkit diff examples/round-1.csv examples/round-2.csv --fail-on-regression
```

See [examples/report.md](examples/report.md) for the output of the first command set.

## Findings format

| Field | Required | Values |
|---|---|---|
| `id` | yes | unique per file, stable across rounds (used by `diff`) |
| `title` | yes | short description |
| `scope` | yes | what was audited, e.g. `product`, `website`, `ios` |
| `area` | yes | impact area, e.g. `Accessibility`, `Navigation` |
| `severity` | yes | `1`–`4` or `cosmetic`, `minor`, `major`, `blocker` |
| `effort` | no | `low`, `medium` (default), `high` |
| `status` | no | `open` (default), `in_progress`, `fixed`, `wont_fix` |
| `heuristic` | no | the rule or WCAG criterion it breaks |
| `recommendation` | no | what to do |
| `evidence` | no | link to a screenshot or design frame |
| `tags` | no | comma or semicolon separated |

**Priority** is `severity × effort weight` (low 3, medium 2, high 1), from 1 to 12. A blocker
that is cheap to fix comes first.

## Development

```bash
pip install -e ".[dev]"
```

```bash
pytest && ruff check .
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and the [roadmap](docs/ROADMAP.md).

## License

MIT
