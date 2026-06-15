from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal

Verdict = Literal["pass", "fail", "warning", "not_applicable", "error"]
Severity = Literal["critical", "warning", "info"]


@dataclass(frozen=True)
class Location:
    kind: str
    id: Any
    point: tuple[float, float, float] | None = None
    note: str = ""


@dataclass(frozen=True)
class Issue:
    severity: Severity
    code: str
    message: str
    locations: tuple[Location, ...] = ()


@dataclass(frozen=True)
class ValidatorResult:
    verdict: Verdict
    measured_value: Any
    threshold: Any
    units: str
    locations: tuple[Location, ...]
    params_used: dict[str, Any]
    geometry_metadata: dict[str, Any]
    limitations: str
    issues: tuple[Issue, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
