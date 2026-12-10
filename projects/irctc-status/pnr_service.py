import os
from typing import Any, Dict, List
import httpx

# --- Constants and Helpers ---
IRCTC_API_URL = "https://api.irctc.dev/api/v1/pnr/{pnr}"
# Default API Key as specified in SPEC.md
DEFAULT_API_KEY = "re_live_c87857c822f4cda64d6b056fca53fc64"


def is_valid_pnr(pnr: str) -> bool:
    """Checks if the PNR is a valid 10-digit string."""
    return isinstance(pnr, str) and len(pnr) == 10 and pnr.isascii() and pnr.isdigit()


def _pick(mapping: Dict[str, Any], *keys: str, default: Any = "") -> Any:
    if not isinstance(mapping, dict):
        return default
    for key in keys:
        if key in mapping:
            val = mapping[key]
            if val is None:
                continue
            if isinstance(val, str) and not val.strip():
                continue
            return val
    return default


def _derive_overall_status(passengers: List[Dict[str, Any]]) -> str:
    statuses = [
        (p.get("current_status") or p.get("booking_status") or "").strip()
        for p in passengers
    ]
    statuses = [s for s in statuses if s]
    if not statuses:
        return "Status Unknown"

    upper_statuses = [s.upper() for s in statuses]
    is_cnf = [any(tok in s for tok in ("CNF", "CONFIRMED")) for s in upper_statuses]
    is_can = [any(tok in s for tok in ("CAN", "CANCELLED")) for s in upper_statuses]
    is_rac = ["RAC" in s for s in upper_statuses]
    is_wl = ["WL" in s for s in upper_statuses]

    if all(is_cnf):
        return "Confirmed"
    if all(is_can):
        return "Cancelled"
    if any(is_cnf) and (any(is_rac) or any(is_wl)):
        return "Partially Confirmed"
    if all(is_rac) or (any(is_rac) and not any(is_wl)):
        return "RAC"
    if any(is_wl):
        return "Waitlisted"
    return statuses[0]


def _derive_confirmation_probability(overall_status: str, passengers: List[Dict[str, Any]]) -> str:
    upper_overall = overall_status.upper()
    if any(tok in upper_overall for tok in ("CONFIRMED", "CNF")) and "PARTIAL" not in upper_overall:
        return "100%"
    if "CANCEL" in upper_overall or upper_overall == "CAN":
        return "0%"
    if "PARTIAL" in upper_overall:
        return "75%"
    if "RAC" in upper_overall:
        return "High"
    if "WAITLIST" in upper_overall or "WL" in upper_overall:
        return "Low"
    return "N/A"


def _normalize_response(api_response: Dict[str, Any], default_pnr: str = "") -> Dict[str, Any]:
    """
    Normalizes the raw API response into the required output structure.
    Supports both top-level and 'data'-wrapped payloads, and camelCase or snake_case keys.
    """
    if not isinstance(api_response, dict):
        raise RuntimeError("API response structure unexpected.")

    nested_data = api_response.get("data")
    payload = nested_data if isinstance(nested_data, dict) else api_response

    if (
        api_response.get("success") is False
        and not isinstance(nested_data, dict)
        and not _pick(
            payload,
            "pnr",
            "pnrNumber",
            "trainNumber",
            "train_number",
            "passengers",
            "passengerList",
            default=None,
        )
    ):
        raise RuntimeError(str(_pick(api_response, "message", "error", default="PNR lookup failed.")))

    # --- Passenger Normalization ---
    raw_passengers = _pick(
        payload,
        "passengers",
        "passengerList",
        "passenger_list",
        "passengerStatus",
        default=[],
    )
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
            "serialNumber",
            "number",
            default=idx,
        )
        b_status = _pick(p_data, "booking_status", "bookingStatus", "bookingStatusDetails", default="")
        c_status = _pick(p_data, "current_status", "currentStatus", "currentStatusDetails", default="")
        normalized_passengers.append({
            "passenger_number": p_num,
            "booking_status": str(b_status),
            "current_status": str(c_status),
        })

    # --- Status and Metadata Normalization ---

    # Chart Status
    raw_chart = _pick(payload, "chart_status", "chartStatus", default=None)
    if raw_chart is None:
        chart_prepared = _pick(payload, "chart_prepared", "chartPrepared", default=None)
        if isinstance(chart_prepared, bool):
            chart_status = "Chart Prepared" if chart_prepared else "Chart Not Prepared"
        elif chart_prepared is not None:
            chart_status = str(chart_prepared)
        else:
            chart_status = "N/A"
    else:
        chart_status = str(raw_chart)

    # Overall Status
    raw_overall = _pick(
        payload,
        "overall_status",
        "overallStatus",
        "pnr_status",
        "pnrStatus",
        "status",
        default=None,
    )
    if isinstance(raw_overall, bool):
        raw_overall = None
    if raw_overall is not None and str(raw_overall).strip():
        overall_status = str(raw_overall).strip()
    else:
        overall_status = _derive_overall_status(normalized_passengers)

    # Confirmation Probability
    raw_prob = _pick(
        payload,
        "confirmation_probability",
        "confirmationProbability",
        "confirm_probability",
        "confirmProbability",
        "probability",
        default=None,
    )
    if isinstance(raw_prob, bool):
        raw_prob = None
    if raw_prob is not None and str(raw_prob).strip():
        confirmation_probability = str(raw_prob).strip()
    else:
        confirmation_probability = _derive_confirmation_probability(overall_status, normalized_passengers)

    # PNR & Source (with fallback to outer api_response if nested)
    raw_pnr = _pick(payload, "pnr", "pnr_number", "pnrNumber", default=None)
    if raw_pnr is None and payload is not api_response:
        raw_pnr = _pick(api_response, "pnr", "pnr_number", "pnrNumber", default=None)
    pnr_val = str(raw_pnr).strip() if raw_pnr is not None else default_pnr

    raw_source = _pick(payload, "source", "data_source", "dataSource", default=None)
    if raw_source is None and payload is not api_response:
        raw_source = _pick(api_response, "source", "data_source", "dataSource", default=None)
    source_val = str(raw_source).strip() if raw_source is not None else "api.irctc.dev"

    # Canonical Mapping
    normalized_response = {
        "pnr": pnr_val or default_pnr,
        "train_number": str(_pick(payload, "train_number", "trainNumber", "train_no", "trainNo", default="")),
        "train_name": str(_pick(payload, "train_name", "trainName", default="")),
        "boarding_station": str(
            _pick(
                payload,
                "boarding_station",
                "boardingStation",
                "boarding_point",
                "boardingPoint",
                "source_station",
                "sourceStation",
                "from_station",
                "fromStation",
                "from",
                "src",
                default="",
            )
        ),
        "destination_station": str(
            _pick(
                payload,
                "destination_station",
                "destinationStation",
                "reservation_upto",
                "reservationUpto",
                "to_station",
                "toStation",
                "destination",
                "to",
                "dest",
                default="",
            )
        ),
        "journey_date": str(
            _pick(
                payload,
                "journey_date",
                "journeyDate",
                "date_of_journey",
                "dateOfJourney",
                "doj",
                "date",
                default="Date Not Available",
            )
        ),
        "chart_status": chart_status,
        "overall_status": overall_status,
        "confirmation_probability": confirmation_probability,
        "passengers": normalized_passengers,
        "source": source_val or "api.irctc.dev",
    }

    return normalized_response


def get_pnr_status(pnr: str) -> Dict[str, Any]:
    """Fetches and normalizes live PNR status from api.irctc.dev."""
    if not is_valid_pnr(pnr):
        raise ValueError("Invalid PNR. Please provide a valid 10-digit numeric PNR.")

    api_key = os.getenv("IRCTC_API_KEY") or DEFAULT_API_KEY
    if not api_key:
        raise RuntimeError("IRCTC_API_KEY is not configured.")

    url = IRCTC_API_URL.format(pnr=pnr)
    try:
        response = httpx.get(
            url,
            headers={"x-api-key": api_key},
            timeout=15.0,
        )
        response.raise_for_status()
        raw_data = response.json()
    except httpx.HTTPStatusError as exc:
        raise RuntimeError(
            f"IRCTC API error ({exc.response.status_code}): {exc}"
        ) from exc
    except httpx.RequestError as exc:
        raise RuntimeError(f"Failed to connect to IRCTC API: {exc}") from exc
    except ValueError as exc:
        raise RuntimeError(f"Invalid JSON received from IRCTC API: {exc}") from exc

    return _normalize_response(raw_data, default_pnr=pnr)
