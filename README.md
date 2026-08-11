# PR Risk Sentinel

> **Know the blast radius before you hit merge.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![GitLab Orbit](https://img.shields.io/badge/Intelligence-GitLab%20Orbit-FC6D26)](#architecture)
[![NVIDIA NIM](https://img.shields.io/badge/AI-NVIDIA%20NIM-76B900)](#nvidia-ai-review-brief)

PR Risk Sentinel turns a merge request diff into a clear, evidence-led review plan. It maps changed files to their dependents and tests, calculates an explainable blast-radius score, and produces a ready-to-post MR report. The included dashboard makes those signals immediate and easy to act on.

## Why it matters

A diff shows what changed. It rarely shows what *depends* on that code, which tests may protect it, or where a small edit can create a wide regression. PR Risk Sentinel fills that context gap before reviewers spend time reconstructing it manually.

| Signal | What it answers | Why reviewers care |
|---|---|---|
| Dependency fan-out | What else relies on this file? | Finds the true blast radius |
| Related tests | Is there a protection net? | Exposes coverage gaps early |
| Explainable score | Where should attention go first? | Makes triage fast and defensible |
| NVIDIA AI brief | What should I verify next? | Converts signals into a focused checklist |

## Dashboard

The Streamlit interface provides a modern risk command center:

- Overall risk, score, high-risk file count, and coverage at a glance
- File-level risk map with dependents, tests, and score
- Safe demo mode, so the UI is useful before credentials are connected
- One-click NVIDIA NIM reviewer brief and downloadable MR-ready Markdown
- Live GitLab + Orbit mode for real merge requests

```bash
pip install -r requirements.txt
streamlit run src/app.py
```

Open the local URL Streamlit prints. Start in demo mode, or enable **Connect to GitLab + Orbit** in the sidebar after configuring credentials.

## Architecture

```text
Merge request
     │
     ▼
GitLab API ─── changed files
     │
     ▼
GitLab Orbit ─── dependents + related tests
     │
     ▼
Risk engine ─── deterministic, explainable score
     ├──────────────────► Streamlit dashboard
     └──────────────────► GitLab MR Markdown comment
                              │
                              ▼
                    NVIDIA NIM (optional AI review brief)
```

## Quick start

1. Create a private `.env` file from the template:

   ```bash
   cp .env.example .env
   ```

   On PowerShell, use `Copy-Item .env.example .env`.

2. Add your GitLab and Orbit credentials:

   ```dotenv
   ORBIT_API_URL=https://your-orbit-host/api/v1
   ORBIT_API_TOKEN=your_orbit_token
   GITLAB_API_URL=https://gitlab.com/api/v4
   GITLAB_API_TOKEN=your_gitlab_token
   GITLAB_PROJECT_ID=your_project_id
   ```

3. Launch the dashboard or run the agent directly:

   ```bash
   streamlit run src/app.py
   python src/agent.py --mr-iid 42
   ```

The agent posts a Markdown risk report to the target MR. It requires GitLab and Orbit configuration; dashboard demo mode does not.

## NVIDIA AI review brief

NVIDIA NIM is used for a short, practical reviewer checklist based on the deterministic risk data. It does not replace scoring or invent hidden graph data.

1. Create an API key in [NVIDIA Build](https://build.nvidia.com/).
2. Add it only to your local `.env` file:

   ```dotenv
   NVIDIA_API_KEY=your_nvidia_api_key
   NVIDIA_MODEL=meta/llama-3.1-70b-instruct
   ```

3. In the dashboard select **Generate with NVIDIA NIM**, or add it to an MR report:

   ```bash
   python src/agent.py --mr-iid 42 --ai-review
   ```

`NVIDIA_API_KEY` is read only from the runtime environment. Never commit it, put it in frontend code, or paste it into an issue. `.env` is already ignored by Git.

## Risk model

The default model intentionally remains easy to audit:

- Every dependent module adds **2 points**.
- A file with no related test adds **10 points**.
- MR risk is **Low** under 15, **Medium** from 15–39, and **High** at 40 or more.

Tune these thresholds in [`src/risk_engine.py`](src/risk_engine.py) for your team’s tolerance and codebase shape.

## Project layout

```text
src/
├── app.py            # Streamlit risk command center
├── agent.py          # MR orchestration and Markdown report
├── risk_engine.py    # Explainable scoring model
├── orbit_client.py   # GitLab Orbit API wrapper
├── gitlab_client.py  # GitLab MR API wrapper
└── nvidia_client.py  # Optional NVIDIA NIM reviewer guidance
```

## Roadmap

- Historical incident-aware scoring
- Team-specific thresholds and policy checks
- Slack/Discord alerts for high-risk merge requests
- Automated verification of affected test suites

## Team

Built for the GitLab Transcend Hackathon by Arush Kumar, Adeel, Aniket, Ayushi, and Abhay.

## License

[MIT](LICENSE)
