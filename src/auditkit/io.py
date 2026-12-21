"""Load findings from CSV, JSON or YAML files."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from auditkit.model import Finding, ValidationError, check_unique_ids


def _read_rows(path: Path) -> list[dict]:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        with path.open(newline="", encoding="utf-8-sig") as fh:
            return list(csv.DictReader(fh))
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
    elif suffix in (".yml", ".yaml"):
        try:
            import yaml
        except ImportError:  # pragma: no cover - depends on environment
            raise ValidationError(
                ["YAML input needs PyYAML: pip install 'auditkit[yaml]'"]
            ) from None
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    else:
        raise ValidationError([f"{path}: unsupported file type '{suffix}' (use .csv, .json or .yaml)"])

    if isinstance(data, dict):
        data = data.get("findings", [])
    if not isinstance(data, list):
        raise ValidationError([f"{path}: expected a list of findings"])
    return data


def load_findings(path: str | Path) -> list[Finding]:
    """Read and validate every finding in ``path``.

    All problems in the file are collected and raised together.
    """
    path = Path(path)
    rows = _read_rows(path)
    findings: list[Finding] = []
    problems: list[str] = []
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            problems.append(f"{path.name} #{index}: expected a mapping")
            continue
        if not any(str(v or "").strip() for v in row.values()):
            continue  # blank spreadsheet row
        try:
            findings.append(Finding.from_dict(row, where=f"{path.name} #{index}"))
        except ValidationError as exc:
            problems.extend(exc.problems)
    if problems:
        raise ValidationError(problems)
    check_unique_ids(findings)
    return findings
