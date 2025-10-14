from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime

app = FastAPI()

# ✅ Abilita CORS per comunicare con frontend e Arduino
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # oppure ["https://tuo-frontend.onrender.com"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🔸 memoria temporanea simulata (puoi sostituire con DB vero in futuro)
log_data = {}

# ✅ Endpoint di test base
@app.get("/")
def root():
    return {"status": "ok", "message": "Backend attivo su Render ✅"}

# ✅ Arduino invia qui i dati
@app.post("/api/dati")
async def ricevi_dati(request: Request):
    data = await request.json()
    device = data.get("device", "arduino-uno-01")
    alarm = data.get("alarm", 0)
    state = data.get("state", "OK" if alarm == 0 else "ALLARME")
    created = datetime.now().isoformat()

    # salva nel log
    log_data.setdefault(device, []).append({
        "device": device,
        "alarm": bool(alarm),
        "state": state,
        "created_at": created,
    })

    print(f"📩 [{device}] → Stato: {state}, Allarme: {alarm}")
    return {"ok": True, "device": device, "state": state}

# ✅ Stato corrente per un device
@app.get("/api/status/{device}")
def stato_corrente(device: str):
    rows = log_data.get(device, [])
    latest = rows[-1] if rows else None
    return {"device": device, "latest": latest}

# ✅ Logs per tabella frontend
@app.get("/api/logs")
def logs(device: str = None, limit: int = 100):
    if device and device in log_data:
        rows = log_data[device][-limit:]
    else:
        rows = sum(log_data.values(), [])[-limit:]
    return {"rows": rows}

# ✅ Reset allarme dal frontend
@app.get("/api/ingest")
def ingest(device: str, alarm: int = 0, state: str = "RESET", note: str = ""):
    created = datetime.now().isoformat()
    log_data.setdefault(device, []).append({
        "device": device,
        "alarm": bool(alarm),
        "state": state,
        "created_at": created,
        "note": note,
    })
    print(f"🔧 Reset allarme su {device}")
    return {"ok": True, "device": device}
