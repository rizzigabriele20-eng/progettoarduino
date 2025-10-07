from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# ✅ Abilita CORS per permettere ad Arduino di inviare richieste
app.add_middleware(
    CORSMiddleware,
    allow_origins=[""],  # Puoi limitare a [""] o al dominio Arduino
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Endpoint di test
@app.get("/")
def root():
    return {"status": "ok", "message": "Backend attivo su Render ✅"}

# ✅ Endpoint che riceve dati da Arduino
@app.post("/test")
async def ricevi_dati(request: Request):
    data = await request.json()
    print("📩 Dati ricevuti da Arduino:", data)
    return {"status": "ricevuto", "data": data}

# ✅ Endpoint di test per browser
@app.get("/ping")
def ping():
    return {"pong": True}
