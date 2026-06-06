"""Thin HTTP client for *arr APIs."""

import requests

_TIMEOUT = 30


class ArrClient:
    """requests.Session wrapper for *arr API v3."""

    def __init__(self, base_url: str, api_key: str) -> None:
        self._base_url = base_url.rstrip("/")
        self._session = requests.Session()
        self._session.headers.update({"X-Api-Key": api_key})

    def get(self, path: str, params: dict | None = None) -> object:
        """GET /api/v3/{path}, return parsed JSON."""
        url = f"{self._base_url}/api/v3/{path.lstrip('/')}"
        response = self._session.get(url, params=params, timeout=_TIMEOUT)
        response.raise_for_status()
        return response.json()

    def put(self, path: str, body: dict) -> object:
        """PUT /api/v3/{path} with JSON body, return parsed JSON."""
        url = f"{self._base_url}/api/v3/{path.lstrip('/')}"
        response = self._session.put(url, json=body, timeout=_TIMEOUT)
        response.raise_for_status()
        return response.json()
