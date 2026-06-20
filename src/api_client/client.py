"""A small, typed REST client for the JSONPlaceholder API.

The client is intentionally thin: it wraps a :class:`requests.Session`,
centralises base URL / timeout / error handling, and exposes one method per
endpoint we exercise in the test suite. Keeping HTTP concerns here means the
tests stay focused on behaviour rather than plumbing.
"""

from __future__ import annotations

from typing import Any

import requests

DEFAULT_BASE_URL = "https://jsonplaceholder.typicode.com"
DEFAULT_TIMEOUT = 10.0  # seconds


class ApiError(RuntimeError):
    """Raised when the API returns a non-2xx response.

    The originating :class:`requests.Response` is attached (when available)
    so callers/tests can assert on the status code.
    """

    def __init__(self, message: str, *, status_code: int | None = None,
                 response: requests.Response | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.response = response


class NotFoundError(ApiError):
    """Raised specifically for 404 responses (a common, expected case)."""


class JsonPlaceholderClient:
    """Typed wrapper around the JSONPlaceholder REST API.

    Parameters
    ----------
    base_url:
        Root URL of the API. Defaults to the public JSONPlaceholder host.
    timeout:
        Per-request timeout in seconds.
    session:
        Optional pre-built :class:`requests.Session` (handy for injecting
        adapters in tests). One is created if not supplied.
    """

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        *,
        timeout: float = DEFAULT_TIMEOUT,
        session: requests.Session | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = session or requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    # -- internal helpers -------------------------------------------------

    def _url(self, path: str) -> str:
        return f"{self.base_url}/{path.lstrip('/')}"

    def _request(self, method: str, path: str, **kwargs: Any) -> requests.Response:
        kwargs.setdefault("timeout", self.timeout)
        try:
            response = self.session.request(method, self._url(path), **kwargs)
        except requests.exceptions.Timeout as exc:
            raise ApiError(f"Request to {self._url(path)} timed out") from exc
        except requests.exceptions.RequestException as exc:
            raise ApiError(f"Request to {self._url(path)} failed: {exc}") from exc

        if response.status_code == 404:
            raise NotFoundError(
                f"Resource not found: {method} {self._url(path)}",
                status_code=404,
                response=response,
            )
        if not response.ok:
            raise ApiError(
                f"Unexpected status {response.status_code} for "
                f"{method} {self._url(path)}",
                status_code=response.status_code,
                response=response,
            )
        return response

    # -- posts ------------------------------------------------------------

    def list_posts(self) -> list[dict[str, Any]]:
        """Return all posts."""
        return self._request("GET", "/posts").json()

    def get_post(self, post_id: int) -> dict[str, Any]:
        """Return a single post by id.

        Raises :class:`NotFoundError` if the post does not exist and
        :class:`ValueError` for an invalid id.
        """
        _require_positive_int("post_id", post_id)
        return self._request("GET", f"/posts/{post_id}").json()

    def create_post(self, *, title: str, body: str, user_id: int) -> dict[str, Any]:
        """Create a post and return the created resource."""
        if not title:
            raise ValueError("title must be a non-empty string")
        if not body:
            raise ValueError("body must be a non-empty string")
        _require_positive_int("user_id", user_id)
        payload = {"title": title, "body": body, "userId": user_id}
        return self._request("POST", "/posts", json=payload).json()

    # -- users ------------------------------------------------------------

    def get_user(self, user_id: int) -> dict[str, Any]:
        """Return a single user by id."""
        _require_positive_int("user_id", user_id)
        return self._request("GET", f"/users/{user_id}").json()

    # -- lifecycle --------------------------------------------------------

    def close(self) -> None:
        self.session.close()

    def __enter__(self) -> "JsonPlaceholderClient":
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()


def _require_positive_int(name: str, value: object) -> None:
    if not isinstance(value, int) or isinstance(value, bool) or value < 1:
        raise ValueError(f"{name} must be a positive integer, got {value!r}")
