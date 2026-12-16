"""HTTP client shared by all API tests.

Wraps ``requests.Session`` so every call gets a base URL, a default timeout and
bounded retries for transient, idempotent failures. Tests never need to repeat
that plumbing (or forget the timeout).
"""

from __future__ import annotations

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

DEFAULT_TIMEOUT = 10  # seconds; a hung connection must never stall CI
RETRYABLE_STATUSES = (429, 502, 503, 504)
IDEMPOTENT_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


class ApiClient(requests.Session):
    def __init__(self, base_url: str, timeout: float = DEFAULT_TIMEOUT, retries: int = 2):
        super().__init__()
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        retry = Retry(
            total=retries,
            backoff_factor=0.5,
            status_forcelist=RETRYABLE_STATUSES,
            allowed_methods=IDEMPOTENT_METHODS,  # never auto-retry POST/PUT/PATCH/DELETE
            raise_on_status=False,
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.mount("https://", adapter)
        self.mount("http://", adapter)
        self.headers.update({"Accept": "application/json"})

    def request(self, method, url, **kwargs):  # noqa: D102
        if not url.startswith(("http://", "https://")):
            url = f"{self.base_url}/{url.lstrip('/')}"
        kwargs.setdefault("timeout", self.timeout)
        return super().request(method, url, **kwargs)
