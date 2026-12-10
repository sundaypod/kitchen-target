import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

PROJECT_DIR = Path(__file__).resolve().parent.parent / "projects" / "irctc-status"
sys.path.insert(0, str(PROJECT_DIR))


def test_project_files_exist():
    assert (PROJECT_DIR / "main.py").is_file(), "main.py is missing"
    assert (PROJECT_DIR / "pnr_service.py").is_file(), "pnr_service.py is missing"
    assert (PROJECT_DIR / "static" / "index.html").is_file(), "static/index.html is missing"


def test_health_endpoint():
    from main import app
    client = TestClient(app)
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_index_serves_html():
    from main import app
    client = TestClient(app)
    resp = client.get("/")
    assert resp.status_code == 200
    assert "text/html" in resp.headers.get("content-type", "")
    assert "PNR" in resp.text


@pytest.mark.parametrize("invalid_pnr", ["12345", "12345678901", "abcdefghij", "12345abcde"])
def test_invalid_pnr_returns_400(invalid_pnr):
    from main import app
    client = TestClient(app)
    resp = client.get(f"/api/pnr/{invalid_pnr}")
    assert resp.status_code == 400
    assert "detail" in resp.json()


def test_valid_pnr_returns_confirmation_status():
    from main import app
    client = TestClient(app)
    pnr = "4123456789"
    resp = client.get(f"/api/pnr/{pnr}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["pnr"] == pnr
    for key in [
        "train_number",
        "train_name",
        "from_station",
        "to_station",
        "date_of_journey",
        "travel_class",
        "chart_prepared",
        "overall_status",
        "confirmation_probability",
        "passengers",
        "source",
    ]:
        assert key in data, f"Missing key: {key}"
    assert isinstance(data["passengers"], list)
    assert len(data["passengers"]) >= 1
    first_pax = data["passengers"][0]
    assert "booking_status" in first_pax
    assert "current_status" in first_pax


def test_pnr_lookup_is_deterministic():
    from main import app
    client = TestClient(app)
    pnr = "8901234567"
    r1 = client.get(f"/api/pnr/{pnr}").json()
    r2 = client.get(f"/api/pnr/{pnr}").json()
    assert r1 == r2
