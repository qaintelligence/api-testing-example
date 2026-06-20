"""Contract tests: every item in a collection must honour the schema.

Whereas ``test_schema.py`` validates a single resource, these assert the
contract across a collection and verify the created-resource contract for the
POST endpoint.
"""

import pytest
import responses
from jsonschema import Draft202012Validator

from tests.conftest import BASE_URL


@pytest.mark.contract
def test_every_post_in_list_matches_schema(client, mocked_api, sample_post, post_schema):
    collection = [
        sample_post,
        {**sample_post, "id": 2, "title": "another title"},
        {**sample_post, "id": 3, "userId": 2},
    ]
    mocked_api.add(responses.GET, f"{BASE_URL}/posts", json=collection, status=200)

    posts = client.list_posts()

    validator = Draft202012Validator(post_schema)
    for post in posts:
        validator.validate(post)


@pytest.mark.contract
def test_created_post_matches_schema(client, mocked_api, post_schema):
    # JSONPlaceholder echoes the body back and assigns id 101.
    created = {
        "id": 101,
        "userId": 7,
        "title": "Release readiness checklist",
        "body": "Smoke + contract + negative all green.",
    }
    mocked_api.add(responses.POST, f"{BASE_URL}/posts", json=created, status=201)

    result = client.create_post(
        title="Release readiness checklist",
        body="Smoke + contract + negative all green.",
        user_id=7,
    )

    Draft202012Validator(post_schema).validate(result)
