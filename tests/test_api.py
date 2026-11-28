import time
import requests


# --- HAPPY PATH TESTS ---

def test_health_endpoint_returns_healthy(base_url):
    response = requests.get(f"{base_url}/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_register_user_creates_new_user(base_url):
    username = f"reg_user_{int(time.time() * 1000)}"
    response = requests.post(
        f"{base_url}/api/auth/register",
        json={"username": username, "password": "Password123!"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["user"]["username"] == username


def test_login_returns_jwt_token(base_url):
    username = f"login_user_{int(time.time() * 1000)}"
    password = "Password123!"
    requests.post(
        f"{base_url}/api/auth/register",
        json={"username": username, "password": password}
    )

    response = requests.post(
        f"{base_url}/api/auth/login",
        json={"username": username, "password": password}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_create_public_event_requires_auth_and_succeeds_with_token(base_url, auth_token):
    headers = {"Authorization": f"Bearer {auth_token}"}
    payload = {
        "title": "Public Summer Meetup",
        "description": "Open for everyone",
        "date": "2026-08-15T18:00:00",
        "location": "Hamburg",
        "is_public": True
    }
    response = requests.post(f"{base_url}/api/events", json=payload, headers=headers)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Public Summer Meetup"
    assert data["is_public"] is True


def test_list_events_returns_200(base_url):
    response = requests.get(f"{base_url}/api/events")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_rsvp_to_public_event_without_token_succeeds(base_url, auth_token):
    headers = {"Authorization": f"Bearer {auth_token}"}
    event_res = requests.post(
        f"{base_url}/api/events",
        json={
            "title": "Open Concert",
            "date": "2026-09-01T20:00:00",
            "is_public": True
        },
        headers=headers
    )
    event_id = event_res.json()["id"]

    rsvp_res = requests.post(
        f"{base_url}/api/rsvps/event/{event_id}",
        json={"attending": True}
    )
    assert rsvp_res.status_code == 201
    assert rsvp_res.json()["event_id"] == event_id
    assert rsvp_res.json()["attending"] is True


# --- ERROR / EDGE CASE TESTS ---

def test_duplicate_username_registration_returns_400(base_url):
    username = f"dup_user_{int(time.time() * 1000)}"
    payload = {"username": username, "password": "Password123!"}

    first_res = requests.post(f"{base_url}/api/auth/register", json=payload)
    assert first_res.status_code == 201

    second_res = requests.post(f"{base_url}/api/auth/register", json=payload)
    assert second_res.status_code == 400


def test_create_event_without_token_returns_401(base_url):
    payload = {
        "title": "Unauthorized Event",
        "date": "2026-10-01T12:00:00"
    }
    response = requests.post(f"{base_url}/api/events", json=payload)
    assert response.status_code == 401


def test_rsvp_to_private_event_without_token_returns_401(base_url, auth_token):
    headers = {"Authorization": f"Bearer {auth_token}"}
    event_res = requests.post(
        f"{base_url}/api/events",
        json={
            "title": "Private VIP Dinner",
            "date": "2026-11-01T19:00:00",
            "is_public": False
        },
        headers=headers
    )
    event_id = event_res.json()["id"]

    rsvp_res = requests.post(
        f"{base_url}/api/rsvps/event/{event_id}",
        json={"attending": True}
    )
    assert rsvp_res.status_code == 401