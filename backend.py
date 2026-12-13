
from fastapi import FastAPI

app = FastAPI(title="VedBet API")


@app.get("/")
def home():
    return {
        "status": "online",
        "message": "VedBet server is running!"
    }


@app.get("/health")
def health():
    return {"status": "ok"}
