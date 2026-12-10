import os
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import httpx
import pytest
from fastapi.testclient import TestClient

PROJECT_DIR = Path(__file__).resolve().parent.parent / "projects" / "irctc-status"
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

import main  # noqa: E402
import pnr_service  # noqa: E402


TEST_API_KEY = "re_live_c87857c822f4cda64d6b056fca53fc64"
SAMPLE_PNR = "4123456789"


def test_missing_api_key_raises_clear_error(monkeypatch):
    monkeypatch.delenv("IRCTC_API_KEY", raising=False)
    with pytest.raises(Exception) as exc_info:
        pnr_service.get_pnr_status(SAMPLE_PNR)
    assert "IRCTC_API_KEY" in str(exc_info.value)


def test_get_pnr_status_calls_irctc_api_and_normalizes(monkeypatch):
    monkeypatch.setenv("IRCTC_API_KEY", TEST_API_KEY)

    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "data": {
            "pnr": SAMPLE_PNR,
            "trainNumber": "12951",
            "trainName": "MUMBAI RAJDHANI",
            "dateOfJourney": "2025-05-15",
            "boardingPoint": "MMCT",
            "destinationStation": "NDLS",
            "chartStatus": "Chart Not Prepared",
            "passengerList": [
                {
                    "passengerNumber": 1,
                    "bookingStatus": "CNF/B2/45",
                    "currentStatus": "CNF/B2/45",
                }
            ],
        }
    }
    mock_response.raise_for_status = MagicMock()

    with patch("pnr_service.httpx.get", return_value=mock_response) as mock_get:
        result = pnr_service.get_pnr_status(SAMPLE_PNR)

    mock_get.assert_called_once()
    call_args, call_kwargs = mock_get.call_args
    assert call_args[0] == f"https://api.irctc.dev/api/v1/pnr/{SAMPLE_PNR}"
    assert call_kwargs["headers"]["x-api-key"] == TEST_API_KEY

    assert result["pnr"] == SAMPLE_PNR
    assert result["train_number"] == "12951"
    assert result["train_name"] == "MUMBAI RAJDHANI"
    assert result["date_of_journey"] == "2025-05-15"
    assert result["boarding_point"] == "MMCT"
    assert result["destination"] == "NDLS"
    assert result["chart_status"] == "Chart Not Prepared"
    assert len(result["passengers"]) == 1
    assert result["passengers"][0]["booking_status"] == "CNF/B2/45"
    assert result["passengers"][0]["current_status"] == "CNF/B2/45"


def test_get_pnr_status_raises_on_http_failure(monkeypatch):
    monkeypatch.setenv("IRCTC_API_KEY", TEST_API_KEY)

    with patch("pnr_service.httpx.get", side_effect=httpx.ConnectError("Network error")):
        with pytest.raises(Exception) as exc_info:
            pnr_service.get_pnr_status(SAMPLE_PNR)
        assert "error" in str(exc_info.value).lower() or "failed" in str(exc_info.value).lower()


def test_api_endpoint_returns_error_when_key_missing(monkeypatch):
    monkeypatch.delenv("IRCTC_API_KEY", raising=False)
    client = TestClient(main.app)
    response = client.get(f"/api/pnr/{SAMPLE_PNR}")
    assert response.status_code >= 400
    body = response.json()
    assert "detail" in body
    assert "IRCTC_API_KEY" in body["detail"]
