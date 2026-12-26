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

"""2 - fail tests and 422"""

def test_duplicate_id(client):
    post(client, "b1", "A", 10, 12)
    r = post(client, "b1", "B", 0, 1)
    assert r.status_code == 409
    assert r.json() == {"detail": "duplicate_id"}

def test_duplicate_id_after_cancel(client):
    post(client, "b1", "A", 10, 12)
    client.delete("/bookings/b1")
    r = post(client, "b1", "B", 12, 14)
    assert r.status_code == 409
    assert r.json() == {"detail": "duplicate_id"}

def test_unknown_room(client):
    r = post(client, "b1", "C", 10, 12)
    assert r.status_code == 404
    assert r.json() == {"detail": "unknown_room"}

def test_invalid_interval(client):
    r1 = post(client, "b1", "A", 11, 10)
    r2 = post(client, "b2", "A", -1, 1)
    r3 = post(client, "b3", "A", 1, 25)
    r4 = post(client, "b4", "A", 5, 5)
    assert r1.status_code == 422
    assert r1.json() == {"detail": "invalid_interval"}  
    assert r2.status_code == 422
    assert r2.json() == {"detail": "invalid_interval"}
    assert r3.status_code == 422  
    assert r3.json() == {"detail": "invalid_interval"}
    assert r4.status_code == 422
    assert r4.json() == {"detail": "invalid_interval"}

def test_overlap(client):
    post(client, "b1", "A", 10, 12)
    r = post(client, "b2", "A", 11, 13)
    assert r.status_code == 409
    assert r.json() == {"detail": "overlap"}

def test_no_overlap(client):
    post(client, "b1", "A", 10, 12)
    r = post(client, "b2", "A", 12, 14)
    assert r.status_code == 201

def test_overlap_check_one_side(client):
    post(client, "b1", "A", 10, 12)
    assert post(client, "b2", "A", 8, 11).status_code == 409   
    assert post(client, "b3", "A", 9, 15).status_code == 409

def test_not_active(client):
    r = client.delete("/bookings/b1")
    assert r.status_code == 404
    assert r.json() == {"detail": "not_active"}

def test_not_active_after_cancel(client):
    post(client, "b1", "A", 10, 12)
    client.delete("/bookings/b1")
    r = client.delete("/bookings/b1")
    assert r.status_code == 404
    assert r.json() == {"detail": "not_active"}

def test_missing_field(client):
    r = client.post("/bookings", json={"id": "b1", "room": "A", "start": 10})
    assert r.status_code == 422
    assert "detail" in r.json()

def test_invalid_json(client):
    r = client.post("/bookings", content="no json", headers={"Content-Type": "application/json"})
    assert r.status_code == 422
    

"""3 - check control test"""

def test_control_scenario(client):
    r1 = post(client, "b1", "A", 10, 12)
    assert r1.status_code == 201 and r1.json() == {"id": "b1"}
    assert client.get("/state").json() == {"active_ids": ["b1"]}

    r2 = post(client, "b2", "A", 11, 12)
    assert r2.status_code == 409 and r2.json() == {"detail": "overlap"}
    assert client.get("/state").json() == {"active_ids": ["b1"]}
    assert post(client, "b3", "A", 12, 13).status_code == 201
    assert post(client, "b4", "B", 10, 12).status_code == 201
    assert client.get("/state").json() == {"active_ids": ["b1", "b3", "b4"]}

    r3 = client.delete("/bookings/b1")
    assert r3.status_code == 204 and r3.content == b""
    assert client.get("/state").json() == {"active_ids": ["b3", "b4"]}

    r4 = post(client, "b1", "A", 10, 12)
    assert r4.status_code == 409 and r4.json() == {"detail": "duplicate_id"}
    assert client.get("/state").json() == {"active_ids": ["b3", "b4"]}

    r5 = post(client, "b5", "A", 10, 12)
    assert r5.status_code == 201
    assert client.get("/state").json() == {"active_ids": ["b3", "b4", "b5"]}
