"""Smoke tests: basic GET happy paths (fully mocked)."""

import pytest
import responses

from tests.conftest import BASE_URL


@pytest.mark.smoke
def test_get_post_returns_expected_post(client, mocked_api, sample_post):
    mocked_api.add(
        responses.GET,
        f"{BASE_URL}/posts/1",
        json=sample_post,
        status=200,
    )

    post = client.get_post(1)

    assert post["id"] == 1
    assert post["userId"] == 1
    assert "title" in post


@pytest.mark.smoke
def test_list_posts_returns_collection(client, mocked_api, sample_post):
    mocked_api.add(
        responses.GET,
        f"{BASE_URL}/posts",
        json=[sample_post, {**sample_post, "id": 2}],
        status=200,
    )

    posts = client.list_posts()

    assert isinstance(posts, list)
    assert len(posts) == 2
    assert posts[0]["id"] == 1


@pytest.mark.smoke
def test_get_user_returns_expected_user(client, mocked_api, sample_user):
    mocked_api.add(
        responses.GET,
        f"{BASE_URL}/users/1",
        json=sample_user,
        status=200,
    )

    user = client.get_user(1)

    assert user["id"] == 1
    assert user["email"] == "Sincere@april.biz"
