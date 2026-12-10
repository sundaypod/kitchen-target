# Specification: Update IRCTC API Key in `pnr_service.py`

## Overview
Update `projects/irctc-status/pnr_service.py` to use the API key `re_live_c87857c822f4cda64d6b056fca53fc64` as the default API key when `IRCTC_API_KEY` is not explicitly overridden in the environment.

## Files
- `projects/irctc-status/pnr_service.py`: Set `re_live_c87857c822f4cda64d6b056fca53fc64` as the default API key used in `get_pnr_status(pnr: str)` when `os.getenv("IRCTC_API_KEY")` is not set.
