from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root():
    r = client.get("/")
    assert r.status_code == 200


def test_list_assets():
    r = client.get("/assets")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_create_asset_validation():
    r = client.post("/assets", json={"type_id": 1, "name": "", "owner_id": 1})
    assert r.status_code == 422


def test_readiness_report():
    r = client.get("/reports/readiness")
    assert r.status_code == 200
    data = r.json()
    assert "readiness_percent" in data
    assert 0 <= data["readiness_percent"] <= 100


def test_self_dependency_forbidden():
    r = client.post("/dependencies", json={"asset_id": 1, "depends_on_id": 1})
    assert r.status_code == 400