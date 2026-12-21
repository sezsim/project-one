"""Data model for audit findings."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum

STATUSES = ("open", "in_progress", "fixed", "wont_fix")
EFFORTS = ("low", "medium", "high")


class ValidationError(ValueError):
    """Raised when a finding or a set of findings is invalid.

    ``problems`` holds one message per problem, so callers can show all of
    them at once instead of failing on the first.
    """

    def __init__(self, problems: list[str]):
        self.problems = problems
        super().__init__("\n".join(problems))


class Severity(IntEnum):
    """Nielsen-style severity scale (1 = cosmetic, 4 = blocker)."""

    COSMETIC = 1
    MINOR = 2
    MAJOR = 3
    BLOCKER = 4

    @classmethod
    def parse(cls, value: object) -> Severity:
        if isinstance(value, Severity):
            return value
        text = str(value).strip().lower()
        if text.isdigit():
            return cls(int(text))
        try:
            return cls[text.upper()]
        except KeyError:
            raise ValueError(f"unknown severity {value!r}") from None

    @property
    def label(self) -> str:
        return self.name.capitalize()


# Lower effort makes a finding cheaper to act on, so it scores higher.
_EFFORT_WEIGHT = {"low": 3, "medium": 2, "high": 1}


@dataclass(frozen=True)
class Finding:
    id: str
    title: str
    scope: str
    area: str
    severity: Severity
    effort: str = "medium"
    status: str = "open"
    heuristic: str = ""
    recommendation: str = ""
    evidence: str = ""
    tags: tuple[str, ...] = field(default_factory=tuple)

    @property
    def priority(self) -> int:
        """Impact/effort score from 1 to 12; higher means do it sooner."""
        return int(self.severity) * _EFFORT_WEIGHT[self.effort]

    @property
    def is_open(self) -> bool:
        return self.status in ("open", "in_progress")

    @classmethod
    def from_dict(cls, raw: dict, where: str = "") -> Finding:
        prefix = f"{where}: " if where else ""
        problems: list[str] = []
        data = {str(k).strip().lower(): v for k, v in raw.items() if k is not None}

        def text(key: str, required: bool = False, default: str = "") -> str:
            value = data.get(key)
            value = "" if value is None else str(value).strip()
            if required and not value:
                problems.append(f"{prefix}missing required field '{key}'")
            return value or default

        fid = text("id", required=True)
        title = text("title", required=True)
        scope = text("scope", required=True)
        area = text("area", required=True)

        severity = Severity.MINOR
        sev_raw = text("severity", required=True)
        if sev_raw:
            try:
                severity = Severity.parse(sev_raw)
            except ValueError as exc:
                problems.append(f"{prefix}{exc} (use 1-4 or cosmetic/minor/major/blocker)")

        effort = text("effort", default="medium").lower()
        if effort not in EFFORTS:
            problems.append(f"{prefix}effort must be one of {', '.join(EFFORTS)}, got {effort!r}")
            effort = "medium"

        status = text("status", default="open").lower().replace(" ", "_").replace("-", "_")
        if status not in STATUSES:
            problems.append(f"{prefix}status must be one of {', '.join(STATUSES)}, got {status!r}")
            status = "open"

        tags_raw = data.get("tags") or ()
        if isinstance(tags_raw, str):
            tags_raw = tags_raw.replace(";", ",").split(",")
        tags = tuple(t.strip() for t in tags_raw if str(t).strip())

        if problems:
            raise ValidationError(problems)

        return cls(
            id=fid,
            title=title,
            scope=scope,
            area=area,
            severity=severity,
            effort=effort,
            status=status,
            heuristic=text("heuristic"),
            recommendation=text("recommendation"),
            evidence=text("evidence"),
            tags=tags,
        )


def check_unique_ids(findings: list[Finding]) -> None:
    seen: dict[str, int] = {}
    for f in findings:
        seen[f.id] = seen.get(f.id, 0) + 1
    dupes = sorted(i for i, n in seen.items() if n > 1)
    if dupes:
        raise ValidationError([f"duplicate id '{d}'" for d in dupes])
