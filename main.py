from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from datetime import datetime
import uvicorn
import os

app = FastAPI()

# CORS: non strettamente necessario se frontend è servito dallo stesso dominio,
# ma lo lasciamo permissivo durante lo sviluppo.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- "DB" in memoria (sostituisci con DB reale se vuoi) ----
log_data = {}

# ---- API ----
@app.post("/api/dati")
async def ricevi_dati(request: Request):
    data = await request.json()
    device = data.get("device", "arduino-uno-01")
    alarm = data.get("alarm", 0)
    state = data.get("state", "OK" if alarm == 0 else "ALLARME")
    created = datetime.utcnow().isoformat()
    log_data.setdefault(device, []).append({
        "device": device,
        "alarm": bool(alarm),
        "state": state,
        "created_at": created,
    })
    print(f"[{device}] {state} alarm={alarm}")
    return {"ok": True}

@app.get("/api/status/{device}")
def stato_corrente(device: str):
    rows = log_data.get(device, [])
    latest = rows[-1] if rows else None
    return {"device": device, "latest": latest}

@app.get("/api/logs")
def logs(device: str = None, limit: int = 100):
    if device and device in log_data:
        rows = log_data[device][-limit:]
    else:
        rows = sum(log_data.values(), [])[-limit:] if log_data else []
    return {"rows": rows}

@app.get("/api/ingest")
def ingest(device: str, alarm: int = 0, state: str = "RESET", note: str = ""):
    created = datetime.utcnow().isoformat()
    log_data.setdefault(device, []).append({
        "device": device,
        "alarm": bool(alarm),
        "state": state,
        "created_at": created,
        "note": note,
    })
    print(f"[INGEST] reset {device} -> state={state} alarm={alarm}")
    return {"ok": True}

@app.get("/ping")
def ping():
    return {"pong": True}

# ---- Serve i file statici (frontend) dalla cartella static/ ----
# Mount sulla root in modo che "/" serva index.html
app.mount("/", StaticFiles(directory="static", html=True), name="static")
