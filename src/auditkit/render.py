"""Render findings as Markdown, HTML or JSON."""

from __future__ import annotations

import html
import json
from datetime import date

from auditkit import __version__
from auditkit.model import Finding
from auditkit.summary import by_area, by_scope, top_priorities


def _md_cell(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def _md_table(headers: list[str], rows: list[list[object]]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for row in rows:
        out.append("| " + " | ".join(_md_cell(c) for c in row) + " |")
    return "\n".join(out)


def _scope_rows(findings: list[Finding]) -> list[list[object]]:
    return [
        [scope, c.total, c.open, c.blocker, c.major, c.minor, c.cosmetic]
        for scope, c in by_scope(findings).items()
    ]


SCOPE_HEADERS = ["Scope", "Findings", "Open", "Blocker", "Major", "Minor", "Cosmetic"]
FINDING_HEADERS = ["ID", "Title", "Area", "Severity", "Effort", "Priority", "Status", "Evidence"]


def _finding_row(f: Finding) -> list[object]:
    return [f.id, f.title, f.area, f.severity.label, f.effort, f.priority, f.status, f.evidence]


def to_markdown(findings: list[Finding], title: str = "UX audit report") -> str:
    parts = [f"# {title}", "", f"_Generated {date.today().isoformat()} by auditkit {__version__}._", ""]

    parts += ["## Summary by scope", "", _md_table(SCOPE_HEADERS, _scope_rows(findings)), ""]

    areas = by_area(findings)
    scopes = list(by_scope(findings))
    parts += [
        "## Findings by area",
        "",
        _md_table(["Area", *scopes], [[a, *row.values()] for a, row in areas.items()]),
        "",
    ]

    top = top_priorities(findings)
    if top:
        parts += [
            "## Top priorities",
            "",
            _md_table(["ID", "Scope", "Title", "Severity", "Effort", "Priority"],
                      [[f.id, f.scope, f.title, f.severity.label, f.effort, f.priority] for f in top]),
            "",
        ]

    for scope in scopes:
        items = sorted((f for f in findings if f.scope == scope), key=lambda f: (-f.priority, f.id))
        parts += [f"## {scope}", "", _md_table(FINDING_HEADERS, [_finding_row(f) for f in items]), ""]
        for f in items:
            if f.recommendation:
                parts.append(f"- **{f.id}**: {f.recommendation}")
        if any(f.recommendation for f in items):
            parts.append("")

    return "\n".join(parts).rstrip() + "\n"


def _html_table(headers: list[str], rows: list[list[object]]) -> str:
    head = "".join(f"<th>{html.escape(h)}</th>" for h in headers)
    body = []
    for row in rows:
        cells = []
        for cell in row:
            text = html.escape(str(cell))
            if isinstance(cell, str) and cell.startswith(("http://", "https://")):
                text = f'<a href="{text}">link</a>'
            cells.append(f"<td>{text}</td>")
        body.append("<tr>" + "".join(cells) + "</tr>")
    return f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table>"


_CSS = """
body{font:15px/1.5 system-ui,sans-serif;max-width:1100px;margin:2rem auto;padding:0 1rem;color:#1d1d1f}
table{border-collapse:collapse;width:100%;margin:.5rem 0 1.5rem}
th,td{border:1px solid #d2d2d7;padding:.4rem .6rem;text-align:left;vertical-align:top}
th{background:#f5f5f7}
.scopes{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:1.5rem}
"""


def to_html(findings: list[Finding], title: str = "UX audit report") -> str:
    scopes = list(by_scope(findings))
    areas = by_area(findings)
    sections = []
    for scope in scopes:
        items = sorted((f for f in findings if f.scope == scope), key=lambda f: (-f.priority, f.id))
        sections.append(
            f"<section><h2>{html.escape(scope)}</h2>"
            + _html_table(FINDING_HEADERS, [_finding_row(f) for f in items])
            + "</section>"
        )
    return (
        "<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\">"
        f"<title>{html.escape(title)}</title><style>{_CSS}</style></head><body>"
        f"<h1>{html.escape(title)}</h1>"
        f"<p><small>Generated {date.today().isoformat()} by auditkit {__version__}</small></p>"
        "<h2>Summary by scope</h2>" + _html_table(SCOPE_HEADERS, _scope_rows(findings))
        + "<h2>Findings by area</h2>"
        + _html_table(["Area", *scopes], [[a, *row.values()] for a, row in areas.items()])
        + "<div class=\"scopes\">" + "".join(sections) + "</div></body></html>\n"
    )


def to_json(findings: list[Finding]) -> str:
    payload = {
        "summary": {s: vars(c) for s, c in by_scope(findings).items()},
        "findings": [
            {
                "id": f.id, "title": f.title, "scope": f.scope, "area": f.area,
                "severity": int(f.severity), "effort": f.effort, "priority": f.priority,
                "status": f.status, "heuristic": f.heuristic,
                "recommendation": f.recommendation, "evidence": f.evidence, "tags": list(f.tags),
            }
            for f in findings
        ],
    }
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


RENDERERS = {"md": to_markdown, "html": to_html}
