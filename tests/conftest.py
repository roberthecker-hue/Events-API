import time
import pytest
import requests

BASE_URL = "http://localhost:5000"


@pytest.fixture
def base_url():
    return BASE_URL


@pytest.fixture
def auth_token(base_url):
    unique_user = f"user_{int(time.time() * 1000)}"
    password = "TestPassword123!"

    reg_res = requests.post(
        f"{base_url}/api/auth/register",
        json={"username": unique_user, "password": password}
    )
    assert reg_res.status_code == 201

    login_res = requests.post(
        f"{base_url}/api/auth/login",
        json={"username": unique_user, "password": password}
    )
    assert login_res.status_code == 200
    return login_res.json()["access_token"]