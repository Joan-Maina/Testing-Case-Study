
import os
import requests
from dotenv import load_dotenv

load_dotenv()


class APIClient:
    def __init__(self):
        self.base_url = os.getenv("API_BASE_URL", "").rstrip("/")
        self.candidate_key = os.getenv("CANDIDATE_KEY")

        if not self.base_url:
            raise ValueError("API_BASE_URL is not configured")

        if not self.candidate_key:
            raise ValueError("CANDIDATE_KEY is not configured")

        self.session = requests.Session()
        self.session.headers.update({
            "X-Candidate-Key": self.candidate_key,
            "Accept": "application/json",
        })

    def request(self, method, path, token=None, **kwargs):
        headers = kwargs.pop("headers", {}).copy()

        if token:
            headers["Authorization"] = f"Bearer {token}"

        return self.session.request(
            method=method,
            url=f"{self.base_url}/{path.lstrip('/')}",
            headers=headers,
            timeout=20,
            **kwargs,
        )
