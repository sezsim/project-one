"""Compare two audit rounds of the same product."""

from __future__ import annotations

from dataclasses import dataclass, field

from auditkit.model import Finding


@dataclass
class AuditDiff:
    new: list[Finding] = field(default_factory=list)
    resolved: list[Finding] = field(default_factory=list)
    reopened: list[Finding] = field(default_factory=list)
    worse: list[tuple[Finding, Finding]] = field(default_factory=list)
    better: list[tuple[Finding, Finding]] = field(default_factory=list)

    @property
    def is_regression(self) -> bool:
        return bool(self.new or self.reopened or self.worse)


def compare(before: list[Finding], after: list[Finding]) -> AuditDiff:
    """Match findings by id and report what changed between rounds.

    A finding that is gone from ``after``, or that is no longer open there,
    counts as resolved.
    """
    old = {f.id: f for f in before}
    cur = {f.id: f for f in after}
    d = AuditDiff()
    for fid, f in cur.items():
        prev = old.get(fid)
        if prev is None:
            if f.is_open:
                d.new.append(f)
            continue
        if prev.is_open and not f.is_open:
            d.resolved.append(f)
        elif not prev.is_open and f.is_open:
            d.reopened.append(f)
        elif f.is_open and f.severity > prev.severity:
            d.worse.append((prev, f))
        elif f.is_open and f.severity < prev.severity:
            d.better.append((prev, f))
    for fid, f in old.items():
        if fid not in cur and f.is_open:
            d.resolved.append(f)
    return d


def to_markdown(d: AuditDiff) -> str:
    lines = ["# Audit comparison", ""]

    def section(title: str, items: list[str]) -> None:
        lines.append(f"## {title} ({len(items)})")
        lines.append("")
        lines.extend(items or ["_None._"])
        lines.append("")

    section("New", [f"- {f.id} [{f.scope}] {f.title} ({f.severity.label})" for f in d.new])
    section("Resolved", [f"- {f.id} [{f.scope}] {f.title}" for f in d.resolved])
    section("Reopened", [f"- {f.id} [{f.scope}] {f.title}" for f in d.reopened])
    section("Got worse", [f"- {b.id} {b.title}: {a.severity.label} -> {b.severity.label}" for a, b in d.worse])
    section("Got better", [f"- {b.id} {b.title}: {a.severity.label} -> {b.severity.label}" for a, b in d.better])
    return "\n".join(lines).rstrip() + "\n"
