import json
from pathlib import Path

import pytest

from auditkit.io import load_findings
from auditkit.model import ValidationError
from auditkit.render import to_html, to_json, to_markdown
from auditkit.summary import by_area, by_scope, top_priorities

EXAMPLES = Path(__file__).parent.parent / "examples"


def test_load_csv_and_yaml():
    assert len(load_findings(EXAMPLES / "round-1.csv")) == 7
    assert [f.id for f in load_findings(EXAMPLES / "findings.yaml")] == ["A-01", "A-02"]


def test_load_json(tmp_path):
    p = tmp_path / "f.json"
    p.write_text(json.dumps([{"id": "1", "title": "t", "scope": "s", "area": "a", "severity": 2}]))
    assert load_findings(p)[0].severity == 2


def test_blank_rows_skipped(tmp_path):
    p = tmp_path / "f.csv"
    p.write_text("id,title,scope,area,severity\n1,t,s,a,2\n,,,,\n")
    assert len(load_findings(p)) == 1


def test_unsupported_type(tmp_path):
    p = tmp_path / "f.txt"
    p.write_text("x")
    with pytest.raises(ValidationError, match="unsupported"):
        load_findings(p)


def test_scopes_never_merged():
    findings = load_findings(EXAMPLES / "round-1.csv")
    scopes = by_scope(findings)
    assert list(scopes) == ["product", "website"]
    assert scopes["product"].total == 4 and scopes["website"].total == 3
    assert by_area(findings)["Accessibility"] == {"product": 1, "website": 1}


def test_top_priorities_order():
    top = top_priorities(load_findings(EXAMPLES / "round-1.csv"), limit=2)
    assert [f.id for f in top] == ["P-02", "P-01"]


def test_markdown_report():
    md = to_markdown(load_findings(EXAMPLES / "round-1.csv"), title="Q4 audit")
    assert md.startswith("# Q4 audit")
    assert "## Summary by scope" in md and "## product" in md and "## website" in md
    assert "| product | 4 | 4 | 1 | 1 | 2 | 0 |" in md


def test_markdown_escapes_pipes(tmp_path):
    p = tmp_path / "f.csv"
    p.write_text("id,title,scope,area,severity\n1,a | b,s,a,2\n")
    assert "a \\| b" in to_markdown(load_findings(p))


def test_html_escapes_and_links(tmp_path):
    p = tmp_path / "f.csv"
    p.write_text("id,title,scope,area,severity,evidence\n1,<script>,s,a,2,https://x.test/1.png\n")
    out = to_html(load_findings(p))
    assert "<script>" not in out.split("<style>")[1].split("</style>")[1]
    assert '<a href="https://x.test/1.png">link</a>' in out


def test_json_report():
    data = json.loads(to_json(load_findings(EXAMPLES / "round-1.csv")))
    assert data["summary"]["website"]["total"] == 3
    assert data["findings"][0]["priority"] == 9
