# Specification: `irctc-status` Live PNR Lookup

## Overview
Update `projects/irctc-status/pnr_service.py` (and `projects/irctc-status/main.py` error handling if needed) to fetch real PNR data from `https://api.irctc.dev/api/v1/pnr/{pnr}` using `httpx`.

## Requirements
1. **API Key Configuration**:
   - Read `IRCTC_API_KEY` from the environment (`os.environ.get("IRCTC_API_KEY")`).
   - Send it in the `x-api-key` HTTP header.
   - If `IRCTC_API_KEY` is missing or blank, raise a clear error (e.g., `RuntimeError("IRCTC_API_KEY environment variable is missing")`).
2. **Live HTTP Fetch (`pnr_service.py`)**:
   - `get_pnr_status(pnr: str) -> Dict[str, Any]` must validate the 10-digit PNR using `is_valid_pnr(pnr)` (raising `ValueError` if invalid).
   - Make a GET request to `https://api.irctc.dev/api/v1/pnr/{pnr}` using `httpx` with `headers={"x-api-key": api_key}`.
   - If the request fails (`httpx.RequestError`, `httpx.HTTPStatusError`, or non-2xx response), raise a clear `RuntimeError` describing the failure.
3. **Response Normalization**:
   - Normalize the JSON response (supporting both top-level and `data`-wrapped payloads, and camelCase or snake_case keys) into:
     - `pnr` (str)
     - `train_number` (str)
     - `train_name` (str)
     - `date_of_journey` (str)
     - `boarding_point` (str)
     - `destination` (str)
     - `chart_status` (str)
     - `passengers` (list of `{passenger_number, booking_status, current_status}`)
4. **FastAPI Endpoint (`main.py`)**:
   - `GET /api/pnr/{pnr}` returns HTTP 400 for invalid PNR, HTTP 502/500 with a clear `detail` message when `IRCTC_API_KEY` is missing or the upstream request fails, and HTTP 200 with the normalized PNR payload on success.
