"""auditkit: turn UX audit findings into consistent, comparable reports."""

from auditkit.io import load_findings
from auditkit.model import Finding, Severity, ValidationError

__all__ = ["Finding", "Severity", "ValidationError", "load_findings"]
__version__ = "0.1.0"
