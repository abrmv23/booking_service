import pytest
from fastapi.testclient import TestClient

import app as service_app
from service import BookingService

@pytest.fixture
def client() -> TestClient:
    service_app.service = service_app.BookingService(["A", "B"])
    return TestClient(service_app.app)


def post(client, bid, room, start, end):
    return client.post("/bookings", json={"id": bid, "room": room, "start": start, "end": end})

"""1 - success tests"""

def test_state_empty(client):
    r = client.get("/state")
    assert r.status_code == 200
    assert r.json() == {"active_ids": []}

def test_create_booking(client):
    r = post(client, "b1", "A", 10, 12)
    assert r.status_code == 201
    assert r.json() == {"id": "b1"}
    assert client.get("/state").json() == {"active_ids": ["b1"]}

def test_create_bounds(client):
    assert post(client, "b1", "A", 0, 24).status_code == 201

def test_delete(client):
    post(client, "b1", "A", 10, 12)
    r = client.delete("/bookings/b1")
    assert r.status_code == 204
    assert r.content == b""

def test_sorted_active_ids(client):
    post(client, "b5", "A", 0, 1)
    post(client, "b3", "B", 0, 1)
    post(client, "b4", "A", 2, 3)
    assert client.get("/state").json() == {"active_ids": ["b3", "b4", "b5"]}

def test_id_validation(client):
    assert post(client, "b x", "A", 10, 12).status_code == 422
    assert post(client, "", "A", 10, 12).status_code == 422
    assert post(client, "?/", "A", 10, 12).status_code == 422
