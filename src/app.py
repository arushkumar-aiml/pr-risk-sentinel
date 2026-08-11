"""PR Risk Sentinel dashboard. Run with: streamlit run src/app.py"""

import os
import sys
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

load_dotenv()
sys.path.insert(0, str(Path(__file__).parent))
from agent import render_report_markdown
from gitlab_client import GitLabClient
from nvidia_client import NvidiaClient
from orbit_client import OrbitClient
from risk_engine import FileRisk, build_risk_report

st.set_page_config(page_title="PR Risk Sentinel", page_icon="🛡️", layout="wide")

st.markdown("""
<style>
    .stApp { background: radial-gradient(circle at 10% 0%, #18274c 0, #0a1020 34%, #070b14 100%); color: #ecf2ff; }
    [data-testid="stHeader"] { background: transparent; }
    .hero { padding: 2.4rem 0 1.5rem; }
    .eyebrow { color: #7dd3fc; font-size: .78rem; font-weight: 800; letter-spacing: .14em; text-transform: uppercase; }
    .hero h1 { font-size: clamp(2.5rem, 5vw, 4.6rem); line-height: .96; margin: .45rem 0 .75rem; letter-spacing: -.06em; }
    .hero p { color: #aebdd7; font-size: 1.08rem; max-width: 43rem; }
    .metric-card { background: linear-gradient(145deg, rgba(30,45,78,.92), rgba(16,24,43,.94)); border: 1px solid rgba(148,163,184,.2); border-radius: 16px; padding: 1.25rem; min-height: 118px; }
    .metric-label { color: #9fb0ca; font-size: .78rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; }
    .metric-value { font-size: 2.25rem; font-weight: 800; margin-top: .25rem; }
    .status { display:inline-block; padding:.34rem .65rem; border-radius:999px; background:rgba(34,197,94,.14); color:#86efac; font-size:.82rem; font-weight:700; }
    div[data-testid="stDataFrame"] { border: 1px solid rgba(148,163,184,.18); border-radius: 14px; overflow: hidden; }
</style>
""", unsafe_allow_html=True)

SAMPLE = [
    FileRisk("src/auth/session.py", ["api/login.py", "api/profile.py", "jobs/sync.py", "web/middleware.py", "admin/users.py", "cli/revoke.py"], []),
    FileRisk("src/api/routes/login.py", ["web/client.py"], ["tests/test_login.py"]),
    FileRisk("src/utils/cache.py", ["api/products.py", "jobs/warm_cache.py"], ["tests/test_cache.py"]),
]


def analyze_live(mr_iid: int) -> tuple[dict, list]:
    gitlab, orbit = GitLabClient(), OrbitClient()
    paths = gitlab.get_mr_changed_files(mr_iid)
    risks = [FileRisk(path, orbit.get_dependents(path), orbit.get_related_tests(path)) for path in paths]
    return build_risk_report(risks), paths


def risk_color(level: str) -> str:
    return "#fb7185" if "High" in level else "#fbbf24" if "Medium" in level else "#4ade80"


st.markdown("""<section class="hero"><div class="eyebrow">GitLab Orbit • NVIDIA NIM</div><h1>Know the blast radius<br>before merge.</h1><p>Turn dependency intelligence into a clear, evidence-led review plan in seconds.</p></section>""", unsafe_allow_html=True)

with st.sidebar:
    st.header("Analysis mode")
    use_live = st.toggle("Connect to GitLab + Orbit", value=False)
    mr_iid = st.number_input("Merge request IID", min_value=1, value=42, disabled=not use_live)
    st.caption("Configure credentials in `.env` or your environment. Keys are never shown in the UI.")
    run = st.button("Analyze merge request", type="primary", use_container_width=True)

if "report" not in st.session_state:
    st.session_state.report, st.session_state.paths = build_risk_report(SAMPLE), [x.path for x in SAMPLE]

if run:
    try:
        if use_live:
            with st.spinner("Mapping dependencies and related tests…"):
                st.session_state.report, st.session_state.paths = analyze_live(mr_iid)
        else:
            st.session_state.report, st.session_state.paths = build_risk_report(SAMPLE), [x.path for x in SAMPLE]
        st.success("Risk map ready.")
    except Exception as exc:
        st.error(f"Analysis could not run: {exc}")

report = st.session_state.report
high_count = sum("High" in item.level for item in report["file_risks"])
tested_count = sum(item.has_test_coverage for item in report["file_risks"])
cols = st.columns(4)
values = [("Overall risk", report["overall_level"]), ("Risk score", str(report["total_score"])), ("High-risk files", str(high_count)), ("Files with tests", f"{tested_count}/{len(report['file_risks'])}")]
for col, (label, value) in zip(cols, values):
    col.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{value}</div></div>', unsafe_allow_html=True)

st.markdown("## Risk map")
rows = [{"File": item.path, "Risk": item.level, "Score": item.score, "Dependents": item.fanout, "Tests": "Covered" if item.has_test_coverage else "Missing"} for item in report["file_risks"]]
st.dataframe(rows, use_container_width=True, hide_index=True, column_config={"Risk": st.column_config.TextColumn("Risk"), "Score": st.column_config.ProgressColumn("Score", min_value=0, max_value=max(20, max((x["Score"] for x in rows), default=20)) )})

left, right = st.columns([1.05, .95], gap="large")
with left:
    st.markdown("## Reviewer priorities")
    if report["untested_files"]:
        st.warning("Add or verify tests for: " + ", ".join(f"`{p}`" for p in report["untested_files"]))
    else:
        st.success("Every changed file has related test coverage.")
    st.markdown("- Review contract changes in high fan-out modules first.\n- Validate failure paths, backwards compatibility, and observability.\n- Confirm the affected tests run in the MR pipeline.")
with right:
    st.markdown("## NVIDIA AI review brief")
    if st.button("Generate with NVIDIA NIM", use_container_width=True):
        try:
            with st.spinner("Asking NVIDIA NIM for a focused review plan…"):
                st.session_state.ai_guidance = NvidiaClient().generate_review_guidance(report)
        except Exception as exc:
            st.error(f"AI brief unavailable: {exc}")
    if guidance := st.session_state.get("ai_guidance"):
        st.markdown(guidance)
    else:
        st.caption("Optional. Set `NVIDIA_API_KEY` to create a concise, risk-aware reviewer checklist.")

st.markdown("## MR-ready summary")
st.code(render_report_markdown(report, st.session_state.paths), language="markdown")
st.download_button("Download Markdown report", render_report_markdown(report, st.session_state.paths), file_name="pr-risk-report.md", use_container_width=False)
