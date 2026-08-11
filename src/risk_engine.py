"""Explainable blast-radius scoring for changed files."""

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
        return bool(self.tests)

    @property
    def score(self) -> int:
        """Two points per dependent; a ten-point penalty for no related tests."""
        return self.fanout * 2 + (0 if self.has_test_coverage else 10)

    @property
    def level(self) -> str:
        if self.score >= 20:
            return "High"
        if self.score >= 8:
            return "Medium"
        return "Low"


def build_risk_report(file_risks: list) -> dict:
    """Aggregate file signals into an MR-level report."""
    total_score = sum(item.score for item in file_risks)
    if total_score >= 40:
        overall = "High"
    elif total_score >= 15:
        overall = "Medium"
    else:
        overall = "Low"
    return {
        "overall_level": overall,
        "total_score": total_score,
        "untested_files": [item.path for item in file_risks if not item.has_test_coverage],
        "file_risks": file_risks,
    }
