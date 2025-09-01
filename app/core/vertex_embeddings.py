"""
Light-weight wrapper around Vertex AI **text-embedding-005**.

✓ Self-contained (no google-cloud-aiplatform dependency)
✓ Works behind corporate proxies
✓ Refreshes OAuth2 token transparently
"""

from __future__ import annotations
from typing import List, Optional
import json, requests, os
from google.auth.transport.requests import Request
from google.oauth2.service_account import Credentials
from langchain.embeddings.base import Embeddings


class VertexEmbeddings(Embeddings):
    def __init__(
        self,
        key_path: str | os.PathLike,
        project: Optional[str] = None,
        location: str = "us-central1",
        timeout: int = 30,
    ):
        self.location = location
        self.timeout = timeout
        self._scopes = ["https://www.googleapis.com/auth/cloud-platform"]

        with open(key_path, "r", encoding="utf-8") as f:
            self._key_dict = json.load(f)

        self.project = project or self._key_dict.get("project_id")

    # ------------- internal -------------------------------------------------
    def _token(self) -> str:
        creds = Credentials.from_service_account_info(self._key_dict, scopes=self._scopes)
        creds.refresh(Request())
        return creds.token

    def _endpoint(self) -> str:
        return (
            f"https://{self.location}-aiplatform.googleapis.com/v1/projects/"
            f"{self.project}/locations/{self.location}"
            "/publishers/google/models/text-embedding-005:predict"
        )

    def _embed_one(self, text: str) -> List[float]:
        resp = requests.post(
            self._endpoint(),
            headers={
                "Authorization": f"Bearer {self._token()}",
                "Content-Type": "application/json",
            },
            json={"instances": [{"content": text}]},
            timeout=self.timeout,
        )
        resp.raise_for_status()
        return resp.json()["predictions"][0]["embeddings"]["values"]

    # ------------- public API ----------------------------------------------
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [self._embed_one(t) for t in texts]

    def embed_query(self, text: str) -> List[float]:
        return self._embed_one(text)
