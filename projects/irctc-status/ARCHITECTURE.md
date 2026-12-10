# Architecture: `irctc-status`

FastAPI and vanilla HTML/JS web application to fetch and display live IRCTC train ticket PNR confirmation status via api.irctc.dev.

- **Preview:** `uvicorn main:app --host 0.0.0.0 --port 8000`
- **Setup:** `pip install fastapi uvicorn httpx`

## Modules & Symbols

- `main.py` — def read_index():, def health_check():, def lookup_pnr(pnr: str):
- `pnr_service.py` — def is_valid_pnr(pnr: str) -> bool:, def _pick(mapping: Dict[str, Any], *keys: str, default: Any = "") -> Any:, def _derive_overall_status(passengers: List[Dict[str, Any]]) -> str:, def _derive_confirmation_probability(overall_status: str, passengers: List[Dict[str, Any]]) -> str:, def _normalize_response(api_response: Dict[str, Any], default_pnr: str = "") -> Dict[str, Any]:, def get_pnr_status(pnr: str) -> Dict[str, Any]:
- `static/index.html`
- `tests/test_order_58.py` — def test_project_files_exist():, def test_health_endpoint():, def test_index_serves_html():, def test_invalid_pnr_returns_400(invalid_pnr):, def test_valid_pnr_returns_confirmation_status():, def test_pnr_lookup_is_deterministic():
- `tests/test_order_59.py` — def test_missing_api_key_raises_clear_error(monkeypatch):, def test_get_pnr_status_calls_irctc_api_and_normalizes(monkeypatch):, def test_get_pnr_status_raises_on_http_failure(monkeypatch):, def test_api_endpoint_returns_error_when_key_missing(monkeypatch):
- `tests/test_order_60.py` — def test_pnr_service_contains_default_api_key():, def test_get_pnr_status_uses_default_key_when_env_unset(monkeypatch):
- `tests/test_order_61.py` — def test_normalize_response_populates_all_fields_for_irctc_payload():, def test_api_pnr_endpoint_returns_complete_fields(monkeypatch):, def test_frontend_uses_matching_normalized_keys():
