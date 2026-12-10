# Specification: Fix Undefined Fields in PNR Status Response

## Problem
Querying PNR `8837117861` produces `undefined` / empty values for Route (`from` -> `to`), Journey Date, Overall Status, Confirmation Probability, and Source, while Train (`MAO TEJAS EXP (22119)`), Chart Status (`Yes`), and Passengers (`2`) are populated.

## Requirements
1. **`projects/irctc-status/pnr_service.py`**:
   - Ensure `_normalize_response(api_response, default_pnr)` handles `api.irctc.dev` payload variants (including nested `data` object, camelCase/snake_case station keys such as `sourceStation`/`boardingPoint`/`fromStation`/`from` and `destinationStation`/`reservationUpto`/`toStation`/`to`, date keys `doj`/`dateOfJourney`/`journeyDate`, status keys `overallStatus`/`pnrStatus`/`status`, probability keys `confirmationProbability`/`confirmProbability`/`probability`, and `source`).
   - Always return a normalized dictionary containing:
     - `pnr` (str)
     - `train_number` (str)
     - `train_name` (str)
     - `boarding_station` (str)
     - `destination_station` (str)
     - `journey_date` (str)
     - `chart_status` (str)
     - `overall_status` (str, derived from passenger statuses if not explicitly provided)
     - `confirmation_probability` (str, derived or defaulted if not explicitly provided)
     - `passengers` (list of normalized passenger dicts)
     - `source` (str, e.g. `"api.irctc.dev"`)
2. **`projects/irctc-status/static/index.html`**:
   - Ensure the frontend JS reads the exact keys returned by `/api/pnr/{pnr}` (with safe fallbacks) so Route, Journey Date, Overall Status, Confirmation Probability, and Source never render as `undefined`.
