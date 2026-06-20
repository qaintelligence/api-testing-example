"""Schema validation: responses must satisfy the JSON Schema files.

These assert the *shape* of payloads independently of specific values, which
is exactly what catches a backend that silently drops or renames a field.
"""

import pytest
import responses
from jsonschema import Draft202012Validator

from tests.conftest import BASE_URL


@pytest.mark.contract
def test_post_payload_matches_schema(client, mocked_api, sample_post, post_schema):
    mocked_api.add(responses.GET, f"{BASE_URL}/posts/1", json=sample_post, status=200)

    post = client.get_post(1)

    Draft202012Validator(post_schema).validate(post)


@pytest.mark.contract
def test_user_payload_matches_schema(client, mocked_api, sample_user, user_schema):
    mocked_api.add(responses.GET, f"{BASE_URL}/users/1", json=sample_user, status=200)

    user = client.get_user(1)

    Draft202012Validator(user_schema).validate(user)


@pytest.mark.contract
def test_schemas_are_themselves_valid(post_schema, user_schema):
    # Guard against authoring a malformed schema.
    Draft202012Validator.check_schema(post_schema)
    Draft202012Validator.check_schema(user_schema)
