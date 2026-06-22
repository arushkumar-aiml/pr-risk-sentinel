"""
agent.py

Main orchestration flow for PR Risk Sentinel.

Flow:
1. Fetch the list of files changed in the MR (via GitLab API).
2. For each changed file, query Orbit for its dependents and related tests.
3. Run the risk engine to compute a blast-radius score.
4. Render a markdown summary and post it as a comment on the MR.

Run:
    python src/agent.py --mr-iid 42
"""

import argparse

from orbit_client import OrbitClient
from gitlab_client import GitLabClient
from risk_engine import FileRisk, build_risk_report


def render_report_markdown(report: dict, changed_files: list) -> str:
    lines = []
    lines.append("### 🛡️ PR Risk Sentinel — Blast Radius Report")
    lines.append("")
    lines.append(f"**Overall risk: {report['overall_level']}** (score: {report['total_score']})")
    lines.append("")
    lines.append(f"This MR touches **{len(changed_files)}** file(s).")
    lines.append("")
    lines.append("| File | Dependents | Test coverage | Risk |")
    lines.append("|---|---|---|---|")

    for fr in report["file_risks"]:
        coverage = "✅" if fr.has_test_coverage else "❌ none found"
        lines.append(f"| `{fr.path}` | {fr.fanout} module(s) | {coverage} | {fr.level} |")

    if report["untested_files"]:
        lines.append("")
        lines.append("**⚠️ No related tests found for:**")
        for path in report["untested_files"]:
            lines.append(f"- `{path}`")

    lines.append("")
    lines.append("_Generated automatically from GitLab Orbit's dependency graph._")
    return "\n".join(lines)


def run(mr_iid: int):
    gitlab = GitLabClient()
    orbit = OrbitClient()

    changed_files = gitlab.get_mr_changed_files(mr_iid)
    if not changed_files:
        print(f"No changed files found for MR !{mr_iid}. Nothing to analyze.")
        return

    file_risks = []
    for path in changed_files:
        dependents = orbit.get_dependents(path)
        tests = orbit.get_related_tests(path)
        file_risks.append(FileRisk(path=path, dependents=dependents, tests=tests))

    report = build_risk_report(file_risks)
    comment = render_report_markdown(report, changed_files)

    gitlab.post_mr_comment(mr_iid, comment)
    print(f"Posted risk report to MR !{mr_iid}:\n\n{comment}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PR Risk Sentinel agent")
    parser.add_argument("--mr-iid", type=int, required=True, help="Merge request IID to analyze")
    args = parser.parse_args()
    run(args.mr_iid)
