"""Shared pytest fixtures for Pharma Wholesale Quota verifier."""

from __future__ import annotations

import os

import pytest
from db_probes import DbProbes
from http_client import ApiClient


@pytest.fixture(scope="session")
def base_url() -> str:
    return os.environ.get("APP_BASE_URL", "http://app:8080").rstrip("/")


@pytest.fixture(scope="session")
def api(base_url: str) -> ApiClient:
    return ApiClient(base_url=base_url)


@pytest.fixture(scope="session")
def db() -> DbProbes:
    return DbProbes()
