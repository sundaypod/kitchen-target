# IRCTC PNR Status Web App

## Overview
A web application to fetch IRCTC ticket confirmation status using a 10-digit PNR number.

## Files
- `projects/irctc-status/main.py`: FastAPI application serving the frontend and PNR API endpoints.
- `projects/irctc-status/pnr_service.py`: PNR validation, live API integration (optional via `IRCTC_API_KEY` env var), and deterministic simulated IRCTC PNR data generator.
- `projects/irctc-status/static/index.html`: Responsive single-page UI for entering a 10-digit PNR, viewing train & passenger confirmation status, and recent PNR history.

## API Endpoints
- `GET /`: Serves `static/index.html`.
- `GET /api/health`: Returns `{"status": "ok"}`.
- `GET /api/pnr/{pnr}`: Validates 10-digit numeric PNR (returns 400 if invalid) and returns JSON with `pnr`, `train_number`, `train_name`, `from_station`, `to_station`, `boarding_point`, `date_of_journey`, `travel_class`, `chart_prepared`, `overall_status`, `confirmation_probability`, `passengers`, and `source`.
