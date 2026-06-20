"""Thin, typed client for the JSONPlaceholder REST API."""

from api_client.client import (
    ApiError,
    JsonPlaceholderClient,
    NotFoundError,
)

__all__ = ["ApiError", "JsonPlaceholderClient", "NotFoundError"]
