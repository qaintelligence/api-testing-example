"""Functional CRUD-ish behaviours for the posts endpoint (mocked)."""

import json

import pytest
import responses

from tests.conftest import BASE_URL


def test_create_post_sends_correct_payload(client, mocked_api):
    created = {
        "id": 101,
        "userId": 3,
        "title": "Flaky test triage",
        "body": "Quarantine, root-cause, then re-enable.",
    }
    mocked_api.add(responses.POST, f"{BASE_URL}/posts", json=created, status=201)

    result = client.create_post(
        title="Flaky test triage",
        body="Quarantine, root-cause, then re-enable.",
        user_id=3,
    )

    # Returned resource has the server-assigned id + echoed fields.
    assert result["id"] == 101
    assert result["title"] == "Flaky test triage"

    # The client serialised exactly the fields the API expects.
    sent = json.loads(mocked_api.calls[0].request.body)
    assert sent == {
        "title": "Flaky test triage",
        "body": "Quarantine, root-cause, then re-enable.",
        "userId": 3,
    }


def test_create_post_sets_json_content_type(client, mocked_api):
    mocked_api.add(
        responses.POST,
        f"{BASE_URL}/posts",
        json={"id": 101, "userId": 1, "title": "t", "body": "b"},
        status=201,
    )

    client.create_post(title="t", body="b", user_id=1)

    content_type = mocked_api.calls[0].request.headers["Content-Type"]
    assert "application/json" in content_type


def test_list_posts_is_empty_when_api_returns_empty(client, mocked_api):
    mocked_api.add(responses.GET, f"{BASE_URL}/posts", json=[], status=200)

    assert client.list_posts() == []


@pytest.mark.parametrize("post_id", [1, 50, 100])
def test_get_post_round_trips_id(client, mocked_api, post_id):
    mocked_api.add(
        responses.GET,
        f"{BASE_URL}/posts/{post_id}",
        json={"id": post_id, "userId": 1, "title": "t", "body": "b"},
        status=200,
    )

    assert client.get_post(post_id)["id"] == post_id
