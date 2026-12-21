"""Command-line interface: ``auditkit validate | report | diff``."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from auditkit import __version__
from auditkit import diff as diffmod
from auditkit.io import load_findings
from auditkit.model import ValidationError
from auditkit.render import RENDERERS, to_json


def _write(text: str, output: str | None) -> None:
    if output:
        Path(output).write_text(text, encoding="utf-8")
        print(f"wrote {output}", file=sys.stderr)
    else:
        sys.stdout.write(text)


def cmd_validate(args: argparse.Namespace) -> int:
    findings = load_findings(args.file)
    scopes = sorted({f.scope for f in findings})
    print(f"ok: {len(findings)} findings in {len(scopes)} scope(s): {', '.join(scopes)}")
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    findings = load_findings(args.file)
    if args.scope:
        findings = [f for f in findings if f.scope == args.scope]
    if args.format == "json":
        text = to_json(findings)
    else:
        text = RENDERERS[args.format](findings, title=args.title)
    _write(text, args.output)
    return 0


def cmd_diff(args: argparse.Namespace) -> int:
    result = diffmod.compare(load_findings(args.before), load_findings(args.after))
    _write(diffmod.to_markdown(result), args.output)
    return 1 if (args.fail_on_regression and result.is_regression) else 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="auditkit", description=__doc__)
    p.add_argument("--version", action="version", version=f"auditkit {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    v = sub.add_parser("validate", help="check a findings file and list every problem")
    v.add_argument("file")
    v.set_defaults(func=cmd_validate)

    r = sub.add_parser("report", help="render a report")
    r.add_argument("file")
    r.add_argument("-f", "--format", choices=["md", "html", "json"], default="md")
    r.add_argument("-o", "--output")
    r.add_argument("--title", default="UX audit report")
    r.add_argument("--scope", help="only include findings from this scope")
    r.set_defaults(func=cmd_report)

    d = sub.add_parser("diff", help="compare two audit rounds")
    d.add_argument("before")
    d.add_argument("after")
    d.add_argument("-o", "--output")
    d.add_argument("--fail-on-regression", action="store_true",
                   help="exit 1 when there are new, reopened or worse findings (for CI)")
    d.set_defaults(func=cmd_diff)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except ValidationError as exc:
        for problem in exc.problems:
            print(f"error: {problem}", file=sys.stderr)
        return 2
    except FileNotFoundError as exc:
        print(f"error: {exc.filename}: no such file", file=sys.stderr)
        return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
