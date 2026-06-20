"""Shared pytest fixtures.

The most important design choice in this repo lives here: the default test
run is fully offline. Mocked tests use the ``mocked_api`` fixture (backed by
the ``responses`` library) so no real network call ever leaves the machine.
Live tests opt in explicitly via the ``live`` marker.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import responses

from api_client import JsonPlaceholderClient

BASE_URL = "https://jsonplaceholder.typicode.com"
SCHEMAS_DIR = Path(__file__).resolve().parents[1] / "schemas"


@pytest.fixture
def base_url() -> str:
    return BASE_URL


@pytest.fixture
def client() -> JsonPlaceholderClient:
    """A client pointed at the canonical base URL.

    For mocked tests, pair this with the ``mocked_api`` fixture; the
    ``responses`` library intercepts requests at the transport layer, so the
    client needs no special configuration.
    """
    with JsonPlaceholderClient(BASE_URL, timeout=2.0) as c:
        yield c


@pytest.fixture
def mocked_api():
    """Activate ``responses`` so all HTTP traffic is stubbed.

    Yields the active :class:`responses.RequestsMock` so individual tests can
    register endpoints. ``assert_all_requests_are_fired`` is left at its
    default (True) to keep stubs honest.
    """
    with responses.RequestsMock() as rsps:
        yield rsps


@pytest.fixture(scope="session")
def post_schema() -> dict:
    return _load_schema("post.schema.json")


@pytest.fixture(scope="session")
def user_schema() -> dict:
    return _load_schema("user.schema.json")


def _load_schema(name: str) -> dict:
    return json.loads((SCHEMAS_DIR / name).read_text(encoding="utf-8"))


# -- sample payloads that mirror the real API shapes ----------------------

@pytest.fixture
def sample_post() -> dict:
    return {
        "userId": 1,
        "id": 1,
        "title": "sunt aut facere repellat provident occaecati",
        "body": "quia et suscipit\nsuscipit recusandae consequuntur",
    }


@pytest.fixture
def sample_user() -> dict:
    return {
        "id": 1,
        "name": "Leanne Graham",
        "username": "Bret",
        "email": "Sincere@april.biz",
        "phone": "1-770-736-8031 x56442",
        "website": "hildegard.org",
        "address": {
            "street": "Kulas Light",
            "suite": "Apt. 556",
            "city": "Gwenborough",
            "zipcode": "92998-3874",
            "geo": {"lat": "-37.3159", "lng": "81.1496"},
        },
        "company": {
            "name": "Romaguera-Crona",
            "catchPhrase": "Multi-layered client-server neural-net",
            "bs": "harness real-time e-markets",
        },
    }
