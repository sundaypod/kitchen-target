from pathlib import Path
import re
from fastapi.testclient import TestClient

import main
import pnr_service


PROJECT_DIR = Path(__file__).resolve().parent.parent / "projects" / "irctc-status"


def test_normalize_response_populates_all_fields_for_irctc_payload():
    sample_payload = {
        "status": True,
        "data": {
            "pnrNumber": "8837117861",
            "trainNumber": "22119",
            "trainName": "MAO TEJAS EXP",
            "sourceStation": "CSMT",
            "destinationStation": "MAO",
            "dateOfJourney": "2025-05-10",
            "chartPrepared": True,
            "passengerList": [
                {"passengerSerialNumber": 1, "bookingStatus": "WL/12", "currentStatus": "CNF/B2/45"},
                {"passengerSerialNumber": 2, "bookingStatus": "WL/13", "currentStatus": "CNF/B2/46"},
            ],
        },
    }

    normalized = pnr_service._normalize_response(sample_payload, default_pnr="8837117861")

    assert normalized["pnr"] == "8837117861"
    assert normalized["train_number"] == "22119"
    assert normalized["train_name"] == "MAO TEJAS EXP"
    assert normalized["boarding_station"] == "CSMT"
    assert normalized["destination_station"] == "MAO"
    assert normalized["journey_date"] == "2025-05-10"
    assert normalized["chart_status"] in ("Yes", "Chart Prepared", "Prepared", True, "True")
    assert normalized["overall_status"] not in (None, "", "undefined")
    assert normalized["confirmation_probability"] not in (None, "", "undefined")
    assert len(normalized["passengers"]) == 2
    assert normalized["source"] not in (None, "", "undefined")


def test_api_pnr_endpoint_returns_complete_fields(monkeypatch):
    def fake_get_pnr_status(pnr: str):
        return pnr_service._normalize_response(
            {
                "pnrNumber": pnr,
                "trainNumber": "22119",
                "trainName": "MAO TEJAS EXP",
                "boardingPoint": "CSMT",
                "reservationUpto": "MAO",
                "doj": "2025-05-10",
                "chartStatus": "Yes",
                "passengerList": [
                    {"passengerSerialNumber": 1, "currentStatus": "CNF/B2/45"},
                    {"passengerSerialNumber": 2, "currentStatus": "CNF/B2/46"},
                ],
            },
            default_pnr=pnr,
        )

    monkeypatch.setattr(main, "get_pnr_status", fake_get_pnr_status)
    client = TestClient(main.app)
    resp = client.get("/api/pnr/8837117861")
    assert resp.status_code == 200
    data = resp.json()

    for key in (
        "pnr",
        "train_number",
        "train_name",
        "boarding_station",
        "destination_station",
        "journey_date",
        "chart_status",
        "overall_status",
        "confirmation_probability",
        "passengers",
        "source",
    ):
        assert key in data, f"Missing key {key} in /api/pnr response"
        assert data[key] not in (None, "", "undefined"), f"Key {key} is empty/undefined"


def test_frontend_uses_matching_normalized_keys():
    html = (PROJECT_DIR / "static" / "index.html").read_text(encoding="utf-8")
    # Ensure frontend references the normalized backend keys so fields don't render as undefined
    for expected_key in (
        "boarding_station",
        "destination_station",
        "journey_date",
        "overall_status",
        "confirmation_probability",
        "source",
    ):
        assert expected_key in html, f"Frontend static/index.html does not reference {expected_key}"
