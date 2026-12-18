"""Rerank a nonprofit search page with Infrai's AI rerank endpoint."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from typing import Any, Protocol
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    """A business response returned in Infrai's documented envelope."""

    def __init__(self, code: str, detail: Any, status: int) -> None:
        super().__init__(f"Infrai request rejected ({code})")
        self.code = code
        self.detail = detail
        self.status = status


class Reranker(Protocol):
    def rerank(self, query: str, candidates: list[str], top_k: int) -> list["RankedResult"]:
        ...


@dataclass(frozen=True)
class SearchDocument:
    title: str
    text: str
    kind: str


@dataclass(frozen=True)
class RankedResult:
    text: str
    score: float


class InfraiReranker:
    def __init__(self, api_key: str, base_url: str = "https://api.infrai.cc") -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

    def rerank(self, query: str, candidates: list[str], top_k: int) -> list[RankedResult]:
        payload = {
            "query": query,
            "candidates": candidates,
            "top_k": top_k,
            "model": "auto",
            "vendor": "cohere",
        }
        envelope = self._post("/v1/ai/rerank", payload)
        data = envelope.get("data") or []
        return [
            RankedResult(text=item.get("text", ""), score=float(item.get("score", 0)))
            for item in data
        ]

    def _post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        request = Request(
            self.base_url + path,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        for attempt in range(3):
            try:
                with urlopen(request, timeout=30) as response:
                    status = response.status
                    body = json.loads(response.read().decode("utf-8"))
            except HTTPError as error:
                status = error.code
                body = json.loads(error.read().decode("utf-8"))
            except URLError as error:
                raise RuntimeError(f"Infrai transport error: {error.reason}") from error

            if not body.get("ok"):
                error = body.get("error") or {}
                if status == 429 and attempt < 2:
                    retry_after = error.get("retry_after", 0)
                    time.sleep(float(retry_after) if retry_after else 2**attempt)
                    continue
                raise InfraiError(str(error.get("code") or "request rejected"), error, status)
            if status >= 500:
                raise RuntimeError(f"Infrai service response: {status}")
            return body
        raise RuntimeError("Infrai request retry budget exhausted")


def rerank_nonprofit_results(
    query: str, documents: list[SearchDocument], reranker: Reranker, top_k: int = 3
) -> list[SearchDocument]:
    """Return the most relevant documents, preserving document metadata."""
    ranked = reranker.rerank(query, [document.text for document in documents], top_k)
    by_text = {document.text: document for document in documents}
    return [by_text[result.text] for result in ranked if result.text in by_text]


def main() -> None:
    api_key = os.environ["INFRAI_API_KEY"]
    documents = [
        SearchDocument("Receipt help", "Download your 2025 donation receipt", "donor_receipt"),
        SearchDocument("Volunteer shift", "Reminder: Saturday food bank shift at 9 AM", "volunteer_reminder"),
        SearchDocument("Campaign report", "Spring campaign report and impact totals", "campaign_report"),
    ]
    results = rerank_nonprofit_results(
        "Where can I get my donation receipt?", documents, InfraiReranker(api_key)
    )
    for result in results:
        print(f"{result.kind}: {result.title}")


if __name__ == "__main__":
    main()
