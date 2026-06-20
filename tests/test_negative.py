"""Negative tests: error handling, timeouts, and input validation."""

import pytest
import requests
import responses

from api_client import ApiError, NotFoundError
from tests.conftest import BASE_URL


@pytest.mark.negative
def test_get_missing_post_raises_not_found(client, mocked_api):
    mocked_api.add(responses.GET, f"{BASE_URL}/posts/999", json={}, status=404)

    with pytest.raises(NotFoundError) as exc_info:
        client.get_post(999)

    assert exc_info.value.status_code == 404


@pytest.mark.negative
def test_server_error_raises_api_error(client, mocked_api):
    mocked_api.add(responses.GET, f"{BASE_URL}/posts/1", json={}, status=500)

    with pytest.raises(ApiError) as exc_info:
        client.get_post(1)

    assert exc_info.value.status_code == 500
    assert not isinstance(exc_info.value, NotFoundError)


@pytest.mark.negative
def test_timeout_is_wrapped_in_api_error(client, mocked_api):
    mocked_api.add(
        responses.GET,
        f"{BASE_URL}/posts/1",
        body=requests.exceptions.Timeout("connection timed out"),
    )

    with pytest.raises(ApiError, match="timed out"):
        client.get_post(1)


@pytest.mark.negative
def test_connection_error_is_wrapped_in_api_error(client, mocked_api):
    mocked_api.add(
        responses.GET,
        f"{BASE_URL}/posts/1",
        body=requests.exceptions.ConnectionError("dns failure"),
    )

    with pytest.raises(ApiError, match="failed"):
        client.get_post(1)


@pytest.mark.negative
@pytest.mark.parametrize("bad_id", [0, -1, "1", 1.5, None, True])
def test_get_post_rejects_invalid_id(client, bad_id):
    with pytest.raises(ValueError):
        client.get_post(bad_id)


@pytest.mark.negative
@pytest.mark.parametrize(
    "kwargs",
    [
        {"title": "", "body": "b", "user_id": 1},
        {"title": "t", "body": "", "user_id": 1},
        {"title": "t", "body": "b", "user_id": 0},
    ],
)
def test_create_post_rejects_bad_input(client, kwargs):
    with pytest.raises(ValueError):
        client.create_post(**kwargs)
