"""Analyze a GitLab merge request and publish its blast-radius report."""

import argparse

from gitlab_client import GitLabClient
from nvidia_client import NvidiaClient
from orbit_client import OrbitClient
from risk_engine import FileRisk, build_risk_report


def render_report_markdown(report: dict, changed_files: list) -> str:
    """Render the deterministic report in a GitLab-friendly Markdown format."""
    lines = [
        "### PR Risk Sentinel — Blast Radius Report",
        "",
        f"**Overall risk: {report['overall_level']}** (score: {report['total_score']})",
        "",
        f"This MR touches **{len(changed_files)}** file(s).",
        "",
        "| File | Dependents | Test coverage | Risk |",
        "|---|---|---|---|",
    ]
    for file_risk in report["file_risks"]:
        coverage = "Covered" if file_risk.has_test_coverage else "Missing"
        lines.append(
            f"| `{file_risk.path}` | {file_risk.fanout} module(s) | {coverage} | {file_risk.level} |"
        )
    if report["untested_files"]:
        lines.extend(["", "**No related tests found for:**"])
        lines.extend(f"- `{path}`" for path in report["untested_files"])
    lines.extend(["", "_Generated from GitLab Orbit's dependency graph._"])
    return "\n".join(lines)


def run(mr_iid: int, ai_review: bool = False):
    gitlab, orbit = GitLabClient(), OrbitClient()
    changed_files = gitlab.get_mr_changed_files(mr_iid)
    if not changed_files:
        print(f"No changed files found for MR !{mr_iid}. Nothing to analyze.")
        return

    file_risks = [
        FileRisk(path, orbit.get_dependents(path), orbit.get_related_tests(path))
        for path in changed_files
    ]
    report = build_risk_report(file_risks)
    comment = render_report_markdown(report, changed_files)
    if ai_review:
        comment += "\n\n### NVIDIA AI review brief\n\n"
        comment += NvidiaClient().generate_review_guidance(report)

    gitlab.post_mr_comment(mr_iid, comment)
    print(f"Posted risk report to MR !{mr_iid}:\n\n{comment}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PR Risk Sentinel agent")
    parser.add_argument("--mr-iid", type=int, required=True, help="Merge request IID to analyze")
    parser.add_argument("--ai-review", action="store_true", help="Add NVIDIA NIM reviewer guidance")
    args = parser.parse_args()
    run(args.mr_iid, ai_review=args.ai_review)
