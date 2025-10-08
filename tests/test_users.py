# tests/test_users.py 
import pytest 

def user_payload(uid=1, name="Chinonso", email="G00403720@atu.ie", age=21, sid="S1234567"): 
    return {"user_id": uid, "name": name, "email": email, "age": age, "student_id": sid}

def test_create_user_ok(client): 
    r = client.post("/api/users", json=user_payload()) 
    assert r.status_code == 201 
    data = r.json() 
    assert data["user_id"] == 1 
    assert data["name"] == "Chinonso" 

def test_duplicate_user_id_conflict(client): 
    client.post("/api/users", json=user_payload(uid=2)) 
    r = client.post("/api/users", json=user_payload(uid=2)) 
    assert r.status_code == 409  # duplicate id -> conflict 
    assert "exists" in r.json()["detail"].lower() 

@pytest.mark.parametrize("bad_sid", ["BAD123", "s1234567", "S123", "S12345678"]) 
def test_bad_student_id_422(client, bad_sid): 
    r = client.post("/api/users", json=user_payload(uid=3, sid=bad_sid)) 
    assert r.status_code == 422  # pydantic validation error 

def test_delete_then_404(client): 
    client.post("/api/users", json=user_payload(uid=10)) 
    r1 = client.delete("/api/users/10") 
    assert r1.status_code == 204 
    r2 = client.delete("/api/users/10") 
    assert r2.status_code == 404  

def test_update_user(client):
    client.post("/api/users", json=user_payload(uid=1))
    updated = user_payload(uid=1, name="Chi", email="Chi@atu.ie", age=21, sid="S1234567")
    r = client.put("/api/users/1", json=updated)
    assert r.status_code == 200
    data = r.json() 
    assert data["user_id"] == 1 
    assert data["name"] == "Chi"

def test_update_user_not_found(client):
    updated = user_payload(uid=999, name="User")   
    r = client.put("/api/users/999", json=updated) 
    assert r.status_code == 404

@pytest.mark.parametrize(
    "Sid",
    [
        "s123",
        "S123",
        "s123456789",
        "S123456789",
    ],
)
def test_update_user_invalid_student_id_422(client, Sid):
    client.post("/api/users", json=user_payload(uid=6))
    invalid_data = user_payload(uid=6)
    invalid_data["student_id"] = Sid
    r = client.put("/api/users/6", json=invalid_data)
    assert r.status_code == 422