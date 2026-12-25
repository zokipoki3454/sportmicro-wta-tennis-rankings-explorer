"""Small, reusable client for the documented Sportmicro tennis rankings endpoint."""

from __future__ import annotations

import json
import os
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class SportmicroAPIError(RuntimeError):
    """Raised when a Sportmicro request fails or returns unusable JSON."""


class SportmicroClient:
    BASE_URL = "https://tennis.sportmicro.com"
    RANKINGS_PATH = "/rankings"

    def __init__(self, api_key: str | None = None, timeout: float = 15.0) -> None:
        self.api_key = api_key if api_key is not None else os.getenv("SPORTMICRO_API_KEY")
        self.timeout = timeout

    def get_rankings(
        self, ranking_type: str = "wta", ranking_class: str = "official", lang: str = "en"
    ) -> list[dict[str, Any]]:
        """Fetch one page of official/live ATP or WTA rankings as raw records."""
        if not self.api_key:
            raise SportmicroAPIError(
                "SPORTMICRO_API_KEY is not set. Configure the key in your environment and retry."
            )
        if ranking_type not in {"atp", "wta"}:
            raise ValueError("ranking_type must be 'atp' or 'wta'")
        if ranking_class not in {"official", "now"}:
            raise ValueError("ranking_class must be 'official' or 'now'")

        query = urlencode({"type": f"eq.{ranking_type}", "class": f"eq.{ranking_class}", "lang": lang})
        request = Request(
            f"{self.BASE_URL}{self.RANKINGS_PATH}?{query}",
            headers={"Authorization": f"Bearer {self.api_key}", "Accept": "application/json"},
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                payload = response.read()
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise SportmicroAPIError(f"Sportmicro returned HTTP {exc.code}: {detail}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise SportmicroAPIError(f"Could not reach Sportmicro: {exc}") from exc

        try:
            data = json.loads(payload)
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise SportmicroAPIError("Sportmicro returned invalid JSON.") from exc
        if not isinstance(data, list) or any(not isinstance(row, dict) for row in data):
            raise SportmicroAPIError("Sportmicro returned an unexpected rankings response; expected an array of objects.")
        return data
