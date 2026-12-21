from pathlib import Path

from auditkit.cli import main
from auditkit.diff import compare
from auditkit.io import load_findings

EXAMPLES = Path(__file__).parent.parent / "examples"


def rounds():
    return load_findings(EXAMPLES / "round-1.csv"), load_findings(EXAMPLES / "round-2.csv")


def test_compare_rounds():
    d = compare(*rounds())
    assert [f.id for f in d.new] == ["P-05"]
    assert sorted(f.id for f in d.resolved) == ["P-01", "P-02", "P-04", "W-02"]
    assert [b.id for _, b in d.worse] == ["P-03"]
    assert [b.id for _, b in d.better] == ["W-03"]
    assert d.is_regression


def test_cli_validate(capsys):
    assert main(["validate", str(EXAMPLES / "round-1.csv")]) == 0
    assert "7 findings in 2 scope(s)" in capsys.readouterr().out


def test_cli_validate_errors(tmp_path, capsys):
    p = tmp_path / "bad.csv"
    p.write_text("id,title,scope,area,severity\n1,,s,a,9\n1,t,s,a,2\n")
    assert main(["validate", str(p)]) == 2
    err = capsys.readouterr().err
    assert "missing required field 'title'" in err


def test_cli_missing_file(capsys):
    assert main(["validate", "nope.csv"]) == 2
    assert "no such file" in capsys.readouterr().err


def test_cli_report_to_file(tmp_path):
    out = tmp_path / "r.html"
    assert main(["report", str(EXAMPLES / "round-1.csv"), "-f", "html", "-o", str(out)]) == 0
    assert out.read_text().startswith("<!DOCTYPE html>")


def test_cli_report_scope_filter(capsys):
    main(["report", str(EXAMPLES / "round-1.csv"), "--scope", "website"])
    out = capsys.readouterr().out
    assert "## website" in out and "## product" not in out


def test_cli_diff_fail_on_regression(capsys):
    args = ["diff", str(EXAMPLES / "round-1.csv"), str(EXAMPLES / "round-2.csv")]
    assert main(args) == 0
    assert main(args + ["--fail-on-regression"]) == 1
    assert "## New (1)" in capsys.readouterr().out
