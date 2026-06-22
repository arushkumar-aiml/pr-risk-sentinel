# 🛡️ PR Risk Sentinel

> **Know the blast radius before you hit merge.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Built with GitLab Orbit](https://img.shields.io/badge/Built%20with-GitLab%20Orbit-orange)](#)
[![Hackathon](https://img.shields.io/badge/GitLab-Transcend%20Hackathon-blueviolet)](#)

Built for the **GitLab Transcend Hackathon** — Showcase Track, powered by **GitLab Orbit** and the **GitLab Duo Agent Platform**.

---

## 🚩 The Problem

When a reviewer opens a merge request, all they see is a diff — a handful of changed lines. What they *don't* see is the **blast radius**: how many other modules quietly depend on the code being touched, and whether the tests that should catch a regression even exist.

That's structural context, and a human reviewer can't reconstruct it just by eyeballing a diff. It's exactly the kind of question GitLab Orbit was built to answer.

## ✨ The Solution

**PR Risk Sentinel** is an agent on the GitLab Duo Agent Platform that:

1. **Listens** for a merge request event.
2. **Queries GitLab Orbit** for the structured dependency graph of every changed file — who imports it, who calls it, what tests reference it.
3. **Computes a risk score** based on fan-out (how widely-used the changed code is) and test coverage gaps.
4. **Posts a clear summary** directly on the MR — before any human reviewer has to dig through the codebase manually.

## 🎯 What Changes for the Developer

Instead of a reviewer asking *"wait, what else uses this function?"* and going spelunking through the codebase, they get the answer immediately, in the MR itself — generated from Orbit's structured understanding of the project, not guesswork.

## 🏗️ Architecture

```
MR opened/updated
      │
      ▼
 agent.py (orchestrator)
      │
      ├──> orbit_client.py   → query dependency graph for changed files
      ├──> risk_engine.py    → compute risk score + flag coverage gaps
      └──> gitlab_client.py  → post markdown summary as MR comment
```

## 📁 Project Structure

```
pr-risk-sentinel/
├── src/
│   ├── orbit_client.py   # Orbit API wrapper (dependency graph queries)
│   ├── gitlab_client.py  # GitLab API wrapper (MR comments)
│   ├── risk_engine.py    # Risk scoring logic
│   └── agent.py          # Main orchestration flow
├── examples/
│   └── sample_output.md  # Example of a generated risk comment
├── requirements.txt
├── LICENSE
└── README.md
```

## ⚙️ Setup

```bash
pip install -r requirements.txt

export ORBIT_API_URL="https://orbit.gitlab.example/api/v1"
export ORBIT_API_TOKEN="your_orbit_token"
export GITLAB_API_URL="https://gitlab.com/api/v4"
export GITLAB_API_TOKEN="your_gitlab_token"
export GITLAB_PROJECT_ID="your_project_id"

python src/agent.py --mr-iid 42
```

## 🔮 What's Next

- Smarter risk scoring using historical incident data (which past changes to a module actually caused regressions).
- Slack/Discord notification hook for high-risk MRs.
- Configurable risk thresholds per team/repo.

## 👥 Team

Built with ❤️ by:

- **Arush Kumar**
- **Adeel**
- **Aniket**
- **Ayushi**
- **Abhay**

## 📄 License

MIT — see [LICENSE](LICENSE).
