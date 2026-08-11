"""Optional NVIDIA NIM integration for concise reviewer guidance."""

import os
from openai import OpenAI


class NvidiaClient:
    """Uses NVIDIA's OpenAI-compatible NIM endpoint without storing secrets."""

    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.api_key = api_key or os.environ.get("NVIDIA_API_KEY")
        self.model = model or os.environ.get(
            "NVIDIA_MODEL", "meta/llama-3.1-70b-instruct"
        )
        if not self.api_key:
            raise ValueError("Set NVIDIA_API_KEY to enable AI review insights.")
        self.client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=self.api_key,
        )

    def generate_review_guidance(self, report: dict) -> str:
        """Return focused, actionable review priorities from deterministic signals."""
        files = [
            {
                "path": item.path,
                "risk": item.level,
                "score": item.score,
                "dependents": item.fanout,
                "has_tests": item.has_test_coverage,
            }
            for item in report["file_risks"]
        ]
        prompt = (
            "You are a senior code reviewer. Based only on this PR risk data, "
            "write 3 to 5 concise, practical reviewer checks. Do not invent code "
            "details. Use Markdown bullets and prioritize the highest-risk files.\n\n"
            f"Overall risk: {report['overall_level']}; score: {report['total_score']}\n"
            f"Files: {files}"
        )
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "Be precise, safety-minded, and concise."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            max_tokens=360,
        )
        return response.choices[0].message.content or "No AI guidance returned."
