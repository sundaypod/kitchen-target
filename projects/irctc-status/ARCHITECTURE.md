# Architecture: `irctc-status`

FastAPI and vanilla HTML/JS web application to fetch and display IRCTC train ticket PNR confirmation status with deterministic simulation fallback.

- **Preview:** `uvicorn main:app --host 0.0.0.0 --port 8000`
- **Setup:** `pip install fastapi uvicorn httpx`

## Modules & Symbols

- `main.py` — def read_index():, def health_check():, def lookup_pnr(pnr: str):
- `pnr_service.py` — def is_valid_pnr(pnr: str) -> bool:, def generate_pnr_data(pnr: str) -> Dict[str, Any]:, def get_pnr_status(pnr: str) -> Dict[str, Any]:
- `static/index.html`
- `tests/test_order_58.py` — def test_project_files_exist():, def test_health_endpoint():, def test_index_serves_html():, def test_invalid_pnr_returns_400(invalid_pnr):, def test_valid_pnr_returns_confirmation_status():, def test_pnr_lookup_is_deterministic():
