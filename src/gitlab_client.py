"""
gitlab_client.py

Thin wrapper around the GitLab REST API for reading merge request diffs
and posting comments back onto the MR.
"""

import os
import requests


class GitLabClient:
    def __init__(self, base_url: str = None, token: str = None, project_id: str = None):
        self.base_url = base_url or os.environ.get("GITLAB_API_URL", "https://gitlab.com/api/v4")
        self.token = token or os.environ.get("GITLAB_API_TOKEN")
        self.project_id = project_id or os.environ.get("GITLAB_PROJECT_ID")
        if not self.token or not self.project_id:
            raise ValueError(
                "GitLab API requires GITLAB_API_TOKEN and GITLAB_PROJECT_ID "
                "(set as env vars or passed explicitly)."
            )
        self.session = requests.Session()
        self.session.headers.update({"PRIVATE-TOKEN": self.token})

    def get_mr_changed_files(self, mr_iid: int) -> list:
        """Return the list of file paths changed in the given MR."""
        resp = self.session.get(
            f"{self.base_url}/projects/{self.project_id}/merge_requests/{mr_iid}/changes"
        )
        resp.raise_for_status()
        changes = resp.json().get("changes", [])
        return [c["new_path"] for c in changes]

    def post_mr_comment(self, mr_iid: int, body: str) -> dict:
        """Post a markdown comment (note) on the given merge request."""
        resp = self.session.post(
            f"{self.base_url}/projects/{self.project_id}/merge_requests/{mr_iid}/notes",
            data={"body": body},
        )
        resp.raise_for_status()
        return resp.json()
