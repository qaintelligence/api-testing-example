"""Live tests against the real JSONPlaceholder API.

These are excluded from the default run (``addopts = -m "not live"``). Run
them explicitly with::

    pytest -m live

They are intentionally light (a couple of GETs) and validate against the same
JSON Schemas the mocked tests use, which doubles as a check that our stubbed
payloads still mirror reality.
"""

import pytest
from jsonschema import Draft202012Validator

from api_client import JsonPlaceholderClient, NotFoundError


@pytest.fixture
def live_client():
    with JsonPlaceholderClient(timeout=10.0) as c:
        yield c


@pytest.mark.live
def test_live_get_post_matches_schema(live_client, post_schema):
    post = live_client.get_post(1)
    Draft202012Validator(post_schema).validate(post)
    assert post["id"] == 1


@pytest.mark.live
def test_live_get_user_matches_schema(live_client, user_schema):
    user = live_client.get_user(1)
    Draft202012Validator(user_schema).validate(user)
    assert user["id"] == 1


@pytest.mark.live
def test_live_missing_post_returns_404(live_client):
    with pytest.raises(NotFoundError):
        live_client.get_post(999999)
