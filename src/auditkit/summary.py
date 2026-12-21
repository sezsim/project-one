"""Aggregate findings into summary tables.

Scopes (for example "product" and "website") are kept apart on purpose:
an audit of two different surfaces should be compared side by side, never
added up into one score.
"""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass

from auditkit.model import Finding, Severity


@dataclass
class Counts:
    total: int = 0
    open: int = 0
    blocker: int = 0
    major: int = 0
    minor: int = 0
    cosmetic: int = 0

    def add(self, f: Finding) -> None:
        self.total += 1
        if f.is_open:
            self.open += 1
        name = f.severity.name.lower()
        setattr(self, name, getattr(self, name) + 1)


def by_scope(findings: list[Finding]) -> OrderedDict[str, Counts]:
    table: OrderedDict[str, Counts] = OrderedDict()
    for f in findings:
        table.setdefault(f.scope, Counts()).add(f)
    return table


def by_area(findings: list[Finding]) -> OrderedDict[str, OrderedDict[str, int]]:
    """Area -> scope -> number of findings, scopes in first-seen order."""
    scopes = list(by_scope(findings))
    table: OrderedDict[str, OrderedDict[str, int]] = OrderedDict()
    for f in sorted(findings, key=lambda f: f.area.lower()):
        row = table.setdefault(f.area, OrderedDict((s, 0) for s in scopes))
        row[f.scope] += 1
    return table


def top_priorities(findings: list[Finding], limit: int = 10) -> list[Finding]:
    open_items = [f for f in findings if f.is_open]
    return sorted(open_items, key=lambda f: (-f.priority, -int(f.severity), f.id))[:limit]


def severity_order() -> list[Severity]:
    return sorted(Severity, reverse=True)
