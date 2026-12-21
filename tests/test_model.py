import pytest

from auditkit.model import Finding, Severity, ValidationError, check_unique_ids


def make(**kw):
    base = {"id": "X-1", "title": "t", "scope": "product", "area": "Nav", "severity": "major"}
    base.update(kw)
    return Finding.from_dict(base)


@pytest.mark.parametrize("raw,expected", [("4", Severity.BLOCKER), ("major", Severity.MAJOR),
                                          (" Minor ", Severity.MINOR), (1, Severity.COSMETIC)])
def test_severity_parse(raw, expected):
    assert Severity.parse(raw) is expected


def test_severity_parse_rejects_unknown():
    with pytest.raises(ValueError):
        Severity.parse("critical")


def test_priority_rewards_low_effort():
    assert make(severity="blocker", effort="low").priority == 12
    assert make(severity="blocker", effort="high").priority == 4
    assert make(severity="cosmetic", effort="high").priority == 1


def test_status_normalised():
    assert make(status="In Progress").status == "in_progress"
    assert make(status="won't fix".replace("'", "")).status == "wont_fix"


def test_all_problems_reported_at_once():
    with pytest.raises(ValidationError) as exc:
        Finding.from_dict({"id": "", "severity": "huge", "effort": "tiny"}, where="row 3")
    msgs = exc.value.problems
    assert any("'id'" in m for m in msgs)
    assert any("'title'" in m for m in msgs)
    assert any("severity" in m for m in msgs)
    assert any("effort" in m for m in msgs)
    assert all(m.startswith("row 3: ") for m in msgs)


def test_tags_from_string():
    assert make(tags="a11y; mobile,").tags == ("a11y", "mobile")


def test_duplicate_ids():
    with pytest.raises(ValidationError, match="duplicate id 'X-1'"):
        check_unique_ids([make(), make()])
