import os
from pathlib import Path
from unittest.mock import MagicMock

import httpx
import pytest

import pnr_service


EXPECTED_API_KEY = "re_live_c87857c822f4cda64d6b056fca53fc64"
PROJECT_DIR = Path(__file__).resolve().parent.parent / "projects" / "irctc-status"


def test_pnr_service_contains_default_api_key():
    pnr_service_path = PROJECT_DIR / "pnr_service.py"
    assert pnr_service_path.exists(), f"Missing {pnr_service_path}"
    content = pnr_service_path.read_text(encoding="utf-8")
    assert EXPECTED_API_KEY in content, (
        f"Expected {EXPECTED_API_KEY} to be configured in pnr_service.py"
    )


def test_get_pnr_status_uses_default_key_when_env_unset(monkeypatch):
    monkeypatch.delenv("IRCTC_API_KEY", raising=False)

    captured = {}

    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {
        "pnr": "1234567890",
        "trainNumber": "12301",
        "trainName": "HOWRAH RAJDHANI",
        "passengers": [
            {"currentStatus": "CNF", "bookingStatus": "B1 24"}
        ],
    }

    def fake_get(url, headers=None, params=None, timeout=None, **kwargs):
        captured["url"] = url
        captured["headers"] = headers or {}
        captured["params"] = params or {}
        return mock_response

    monkeypatch.setattr(httpx, "get", fake_get)

    result = pnr_service.get_pnr_status("1234567890")
    assert isinstance(result, dict)
    assert result.get("pnr") == "1234567890"

    header_values = " ".join(str(v) for v in captured.get("headers", {}).values())
    assert EXPECTED_API_KEY in header_values, (
        f"Expected {EXPECTED_API_KEY} in request headers, got: {captured.get('headers')}"
    )
