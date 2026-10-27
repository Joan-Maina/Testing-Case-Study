
import os
import pytest
from clients.api_client import APIClient


@pytest.fixture
def api():
    return APIClient()


@pytest.fixture
def rider_token():
    token = os.getenv("RIDER_TOKEN")
    if not token:
        pytest.fail(
            "RIDER_TOKEN is missing. Check your .env configuration."
        )
    return token

@pytest.fixture
def driver_token():
    token = os.getenv("DRIVER_TOKEN")
    if not token:
        pytest.fail("DRIVER_TOKEN is not configured")
    return token