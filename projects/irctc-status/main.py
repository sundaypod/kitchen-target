from pathlib import Path
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import FileResponse, HTMLResponse
from pnr_service import get_pnr_status, is_valid_pnr

app = FastAPI(title="IRCTC PNR Status")

STATIC_DIR = Path(__file__).resolve().parent / "static"


@app.get("/")
def read_index():
    index_path = STATIC_DIR / "index.html"
    if index_path.is_file():
        return FileResponse(index_path, media_type="text/html")
    return HTMLResponse("<h1>IRCTC PNR Status</h1>")


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


@app.get("/api/pnr/{pnr}")
def lookup_pnr(pnr: str):
    if not is_valid_pnr(pnr):
        raise HTTPException(
            status_code=400,
            detail="Invalid PNR. Please provide a valid 10-digit numeric PNR.",
        )

    try:
        result = get_pnr_status(pnr)
        return result

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except RuntimeError as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(e))
