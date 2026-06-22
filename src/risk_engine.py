"""
risk_engine.py

Computes a lightweight "blast radius" risk score for a set of changed
files, using dependency fan-out and test-coverage-gap signals pulled
from Orbit.

Scoring is intentionally simple and explainable — every score should
be traceable to a clear reason a human reviewer can understand at a
glance, not a black-box number.
"""

from dataclasses import dataclass, field


@dataclass
class FileRisk:
    path: str
    dependents: list = field(default_factory=list)
    tests: list = field(default_factory=list)

    @property
    def fanout(self) -> int:
        return len(self.dependents)

    @property
    def has_test_coverage(self) -> bool:
        return len(self.tests) > 0

    @property
    def score(self) -> int:
        """
        Simple, explainable scoring:
        - Each dependent module adds 2 points (wider blast radius).
        - No test coverage at all adds a flat 10-point penalty.
        """
        base = self.fanout * 2
        penalty = 10 if not self.has_test_coverage else 0
        return base + penalty

    @property
    def level(self) -> str:
        if self.score >= 20:
            return "🔴 High"
        if self.score >= 8:
            return "🟠 Medium"
        return "🟢 Low"


def build_risk_report(file_risks: list) -> dict:
    """
    Aggregate per-file risk into an overall MR-level report.
    """
    total_score = sum(f.score for f in file_risks)
    untested = [f.path for f in file_risks if not f.has_test_coverage]

    if total_score >= 40:
        overall = "🔴 High"
    elif total_score >= 15:
        overall = "🟠 Medium"
    else:
        overall = "🟢 Low"

    return {
        "overall_level": overall,
        "total_score": total_score,
        "untested_files": untested,
        "file_risks": file_risks,
    }
