"""
orbit_client.py

Thin wrapper around the GitLab Orbit API for querying a project's
structured dependency graph. Orbit exposes the relationships between
files, modules, and tests that AI agents need to reason about code
the way a senior engineer would.

Swap BASE_URL / auth for your actual Orbit instance — this client is
intentionally minimal so it's easy to adapt to the real API surface.
"""

import os
import requests


class OrbitClient:
    def __init__(self, base_url: str = None, token: str = None):
        self.base_url = base_url or os.environ.get("ORBIT_API_URL")
        self.token = token or os.environ.get("ORBIT_API_TOKEN")
        if not self.base_url or not self.token:
            raise ValueError(
                "Orbit API requires ORBIT_API_URL and ORBIT_API_TOKEN "
                "(set as env vars or passed explicitly)."
            )
        self.session = requests.Session()
        self.session.headers.update({"Authorization": f"Bearer {self.token}"})

    def get_dependents(self, file_path: str) -> list:
        """
        Return the list of files/modules that depend on (import or call)
        the given file, according to Orbit's structured code graph.
        """
        resp = self.session.get(
            f"{self.base_url}/graph/dependents",
            params={"path": file_path},
        )
        resp.raise_for_status()
        return resp.json().get("dependents", [])

    def get_related_tests(self, file_path: str) -> list:
        """
        Return the list of test files Orbit has linked to the given
        source file, based on call-graph and historical coverage data.
        """
        resp = self.session.get(
            f"{self.base_url}/graph/tests",
            params={"path": file_path},
        )
        resp.raise_for_status()
        return resp.json().get("tests", [])

    def get_module_summary(self, file_path: str) -> dict:
        """
        Return Orbit's structured summary of a file: what it exports,
        what it imports, and a short natural-language description if
        available.
        """
        resp = self.session.get(
            f"{self.base_url}/graph/summary",
            params={"path": file_path},
        )
        resp.raise_for_status()
        return resp.json()
