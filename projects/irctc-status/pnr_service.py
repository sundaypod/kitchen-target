import os
import httpx
from typing import Dict, Any

# --- Constants and Helpers ---
IRCTC_API_URL = "https://api.irctc.dev/api/v1/pnr/{pnr}"


def is_valid_pnr(pnr: str) -> bool:
    """Checks if the PNR is a valid 10-digit string."""
    return isinstance(pnr, str) and len(pnr) == 10 and pnr.isascii() and pnr.isdigit()


def _pick(mapping: Dict[str, Any], *keys: str, default: Any = "") -> Any:
    for key in keys:
        if key in mapping and mapping[key] is not None:
            return mapping[key]
    return default


def _normalize_response(api_response: Dict[str, Any], default_pnr: str = "") -> Dict[str, Any]:
    """
    Normalizes the raw API response into the required output structure.
    Supports both top-level and 'data'-wrapped payloads, and camelCase or snake_case keys.
    """
    if not isinstance(api_response, dict):
        raise RuntimeError("API response structure unexpected.")

    payload = api_response["data"] if isinstance(api_response.get("data"), dict) else api_response

    raw_passengers = _pick(payload, "passengers", "passengerList", "passenger_list", default=[])
    if not isinstance(raw_passengers, list):
        raw_passengers = []

    normalized_passengers = []
    for idx, p_data in enumerate(raw_passengers, start=1):
        if not isinstance(p_data, dict):
            continue
        p_num = _pick(
            p_data,
            "passenger_number",
            "passengerNumber",
            "passenger_serial_number",
            "passengerSerialNumber",
            default=idx,
        )
        b_status = _pick(p_data, "booking_status", "bookingStatus", default="")
        c_status = _pick(p_data, "current_status", "currentStatus", default="")
        normalized_passengers.append({
            "passenger_number": p_num,
            "booking_status": str(b_status),
            "current_status": str(c_status),
        })

    raw_chart = _pick(payload, "chart_status", "chartStatus", default=None)
    if raw_chart is None:
        chart_prepared = _pick(payload, "chart_prepared", "chartPrepared", default=None)
        if isinstance(chart_prepared, bool):
            chart_status = "Chart Prepared" if chart_prepared else "Chart Not Prepared"
        elif chart_prepared is not None:
            chart_status = str(chart_prepared)
        else:
            chart_status = ""
    else:
        chart_status = str(raw_chart)

    return {
        "pnr": str(_pick(payload, "pnr", "pnr_number", "pnrNumber", default=default_pnr)),
        "train_number": str(_pick(payload, "train_number", "trainNumber", "train_no", "trainNo", default="")),
        "train_name": str(_pick(payload, "train_name", "trainName", default="")),
        "date_of_journey": str(
            _pick(payload, "date_of_journey", "dateOfJourney", "doj", "journey_date", "journeyDate", default="")
        ),
        "boarding_point": str(
            _pick(
                payload,
                "boarding_point",
                "boardingPoint",
                "boarding_station",
                "boardingStation",
                "from_station",
                "fromStation",
                "source_station",
                "sourceStation",
                default="",
            )
        ),
        "destination": str(
            _pick(
                payload,
                "destination",
                "destination_station",
                "destinationStation",
                "reservation_upto",
                "reservationUpto",
                "to_station",
                "toStation",
                default="",
            )
        ),
        "chart_status": chart_status,
        "passengers": normalized_passengers,
    }


def get_pnr_status(pnr: str) -> Dict[str, Any]:
    """
    Fetches the live PNR status from the IRCTC API.

    Raises:
        ValueError: If the PNR is invalid.
        RuntimeError: If API key is missing or the external request fails.
    """
    if not is_valid_pnr(pnr):
        raise ValueError("Invalid PNR")

    api_key = (os.environ.get("IRCTC_API_KEY") or "").strip()
    if not api_key:
        raise RuntimeError("IRCTC_API_KEY environment variable is missing")

    url = IRCTC_API_URL.format(pnr=pnr)
    headers = {"x-api-key": api_key}

    try:
        response = httpx.get(url, headers=headers, timeout=10.0)
        status_code = getattr(response, "status_code", None)
        if isinstance(status_code, int) and not (200 <= status_code < 300):
            raise RuntimeError(f"IRCTC API responded with status {status_code}.")
        response.raise_for_status()
        raw_data = response.json()
        return _normalize_response(raw_data, default_pnr=pnr)
    except RuntimeError:
        raise
    except httpx.HTTPStatusError as e:
        raise RuntimeError(f"IRCTC API responded with status {e.response.status_code}.") from e
    except httpx.RequestError as e:
        raise RuntimeError(f"Failed to contact IRCTC API: {e}") from e
    except Exception as e:
        raise RuntimeError(f"An unexpected error occurred during API call: {e}") from e
