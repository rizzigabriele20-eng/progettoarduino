from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import datetime
import os

app = FastAPI()

# ✅ Abilita CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Memoria temporanea ---
latest_status = {
    "device": None,
    "alarm": False,
    "state": "OK",
    "created_at": datetime.datetime.now().isoformat()
}

logs = []

# ✅ Serve index.html dalla stessa cartella
@app.get("/")
def serve_frontend():
    current_dir = os.path.dirname(os.path.abspath(_file_))
    return FileResponse(os.path.join(current_dir, "index.html"))

# ✅ Endpoint di test
@app.get("/ping")
def ping():
    return {"pong": True}

# ✅ Riceve dati da Arduino
@app.post("/api/ingest")
async def ricevi_dati(request: Request):
    data = await request.json()
    device = data.get("device", "arduino-uno-01")
    alarm = bool(data.get("alarm", False))
    state = data.get("state", "OK")

    latest_status.update({
        "device": device,
        "alarm": alarm,
        "state": state,
        "created_at": datetime.datetime.now().isoformat()
    })
    logs.append(latest_status.copy())
    if len(logs) > 50:
        logs.pop(0)

    print("📩 Ricevuto da Arduino:", data)
    return {"status": "ok", "received": data}

# ✅ Stato attuale per frontend
@app.get("/api/status/{device}")
def stato(device: str):
    if latest_status["device"] == device:
        return {"device": device, "latest": latest_status}
    else:
        return {"device": device, "latest": None}

# ✅ Log recenti
@app.get("/api/logs")
def get_logs(device: str = None, limit: int = 20):
    filt = [l for l in logs if (not device or l["device"] == device)]
    return {"rows": filt[-limit:]}

# ✅ Reset allarme
@app.get("/api/reset")
def reset_allarme(device: str = None):
    latest_status["alarm"] = False
    latest_status["state"] = "RESET"
    latest_status["created_at"] = datetime.datetime.now().isoformat()
    logs.append(latest_status.copy())
    return {"status": "reset", "device": device}
